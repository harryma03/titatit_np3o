import torch

from configs.base.legged_robot import LeggedRobot
from configs.d1.d1_flat_config import D1Flat
from configs.d1.d1_rough_config import D1Rough


class TitatitControl:
    """Shared control for the two back-to-back TITA assemblies."""

    def _init_buffers(self):
        super()._init_buffers()
        self.hip_joint_indices = [i for i, name in enumerate(self.dof_names) if name.endswith('leg_1')]
        self.foot_joint_indices = [i for i, name in enumerate(self.dof_names) if name.endswith('leg_4')]
        self.leg_joint_indices = [i for i in range(self.num_dof) if i not in self.foot_joint_indices]
        self.diagonal_joint_pairs = [
            ([self.dof_names.index(f'F_joint_{side}_leg_{i}') for i in range(1, 4)],
             [self.dof_names.index(f'R_joint_{side}_leg_{i}') for i in range(1, 4)])
            for side in ('left', 'right')
        ]
        if not self.cfg.domain_rand.randomize_motor:
            self.motor_strength.fill_(1.)
        if not self.cfg.domain_rand.randomize_kpkd:
            self.kp_factor.fill_(1.)
            self.kd_factor.fill_(1.)

    def _compute_torques(self, actions):
        if self.cfg.control.use_filter:
            actions = self._low_pass_action_filter(actions)
        targets = actions * self.cfg.control.action_scale
        targets[:, self.hip_joint_indices] *= self.cfg.control.hip_scale_reduction
        if self.cfg.domain_rand.randomize_lag_timesteps:
            self.lag_buffer = torch.cat((self.lag_buffer[:, 1:], targets.unsqueeze(1)), dim=1)
            targets = self.lag_buffer[self.num_envs_indexes, self.randomized_lag]

        # Joint position PD; wheel position is intentionally absent from wheel PD.
        self.joint_pos_target = targets + self.default_dof_pos
        position_error = self.joint_pos_target - self.dof_pos
        position_error[:, self.foot_joint_indices] = targets[:, self.foot_joint_indices]
        torques = self.kp_factor * self.p_gains * position_error - self.kd_factor * self.d_gains * self.dof_vel
        torques *= self.motor_strength
        return torch.clip(torques, -self.torque_limits, self.torque_limits)

    def compute_observations(self):
        self.dof_pos[:, self.foot_joint_indices] = 0.
        LeggedRobot.compute_observations(self)
        if self.cfg.terrain.measure_heights:
            start = self.cfg.env.n_proprio
            end = start + self.cfg.env.n_scan
            self.obs_buf[:, start:end] = torch.clip(
                self.root_states[:, 2:3] - self.cfg.rewards.base_height_target - self.measured_heights,
                -1., 1.
            ) * self.obs_scales.height_measurements


class TitatitFlat(TitatitControl, D1Flat):
    def _cost_dof_vel_limits(self):
        indices = self.leg_joint_indices
        excess = (self.dof_vel[:, indices].abs() - self.dof_vel_limits[indices] * self.cfg.rewards.soft_dof_vel_limit)
        return torch.clamp(-self.projected_gravity[:, 2], 0., 1.) * excess.clamp(0., 1.).sum(dim=1)

    def _cost_default_joint(self):
        indices = [i for i in self.leg_joint_indices if i not in self.hip_joint_indices]
        error = (self.dof_pos[:, indices] - self.default_dof_pos[:, indices]).abs().sum(dim=1)
        return torch.clamp(-self.projected_gravity[:, 2], 0., 1.) * error


class TitatitRough(TitatitControl, D1Rough):
    def _init_buffers(self):
        super()._init_buffers()
        self.frequency = self.cfg.rewards.gait_frequency
        # The rear local left wheel is the global rear right wheel.
        diagonal = [self.gym.find_actor_rigid_body_handle(self.envs[0], self.actor_handles[0], name)
                    for name in ('F_left_leg_4', 'R_left_leg_4')]
        self.trot_gait.zero_()
        for index, body in enumerate(self.feet_indices.tolist()):
            if body in diagonal:
                self.trot_gait[:, index] = torch.pi

    def compute_observations(self):
        super().compute_observations()
        # D1 rough gives the critic four extra gait phase observations.
        start = self.cfg.env.n_proprio + self.cfg.env.n_scan + self.cfg.env.n_priv_latent - 4
        self.obs_buf = torch.cat((self.obs_buf[:, :start], torch.sin(self.phase), self.obs_buf[:, start:]), dim=1)

    def _reward_foot_mirror(self):
        # Diagonally opposite legs have the same local TITA joint frame.
        errors = [(self.dof_pos[:, front] - self.dof_pos[:, rear]).square().sum(dim=1)
                  for front, rear in self.diagonal_joint_pairs]
        return 0.5 * (errors[0] + errors[1])

    def _reward_hip_target_error(self):
        hip_ids = self.hip_joint_indices

        target = self.joint_pos_target[:, hip_ids]
        actual = self.dof_pos[:, hip_ids]

        error = torch.abs(target - actual)

        # 允许约 11.5° 的正常承载误差
        excess = torch.relu(error - 0.20)

        return torch.mean(excess.square(), dim=1)
