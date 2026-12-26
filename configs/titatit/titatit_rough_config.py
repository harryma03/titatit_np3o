from configs.base.legged_robot_config import LeggedRobotCfg, LeggedRobotCfgPPO


class TitatitRoughCfg(LeggedRobotCfg):
    class env(LeggedRobotCfg.env):
        num_envs = 4096
        num_actions = 16
        n_proprio = 60
        n_scan = 187
        # Contacts, lag, mass/COM, friction, restitution, motor strength, KP, KD, gait phase.
        n_priv_latent = 4 + 1 + 4 + 1 + 1 + 16 + 16 + 16 + 4
        history_len = 10
        num_observations = n_proprio + n_scan + history_len * n_proprio + n_priv_latent
        num_privileged_obs = None
        env_spacing = 3.0
        episode_length_s = 20
        send_timeouts = True
        history_encoding = True
        include_foot_contacts = True
        contact_buf_len = 100

    class init_state(LeggedRobotCfg.init_state):
        # Default stance height 0.385 m plus reset clearance.
        pos = [0.0, 0.0, 0.43]
        rot = [0.0, 0.0, 0.0, 1.0]
        lin_vel = [0.0, 0.0, 0.0]
        ang_vel = [0.0, 0.0, 0.0]
        default_joint_angles = {
            'F_joint_left_leg_1': 0,
            'F_joint_left_leg_2': 0.8,
            'F_joint_left_leg_3': -1.5,
            'F_joint_left_leg_4': 0,

            'F_joint_right_leg_1': 0,
            'F_joint_right_leg_2': 0.8,
            'F_joint_right_leg_3': -1.5,
            'F_joint_right_leg_4': 0,

            'R_joint_left_leg_1': 0,
            'R_joint_left_leg_2': 0.8,
            'R_joint_left_leg_3': -1.5,
            'R_joint_left_leg_4': 0,

            'R_joint_right_leg_1': 0,
            'R_joint_right_leg_2': 0.8,
            'R_joint_right_leg_3': -1.5,
            'R_joint_right_leg_4': 0,
        }

    class control(LeggedRobotCfg.control):
        control_type = 'P'
        stiffness = {'leg_1': 40.0, 'leg_2': 40.0, 'leg_3': 40.0, 'leg_4': 10.0}  # [N*m/rad]
        damping = {'leg_1': 1.0, 'leg_2': 1.0, 'leg_3': 1.0, 'leg_4': 0.5}  # [N*m*s/rad]
        action_scale = 0.25
        decimation = 4
        hip_scale_reduction = 0.4
        use_filter = True

    class commands(LeggedRobotCfg.commands):
        curriculum = False
        max_curriculum = 1.0
        num_commands = 4
        resampling_time = 10.0  # seconds
        heading_command = True
        global_reference = False

        class ranges:
            lin_vel_x = [-1.0, 1.0]  # [m/s]
            lin_vel_y = [-1.0, 1.0]  # [m/s]
            ang_vel_yaw = [-1, 1]  # [rad/s]
            heading = [-3.14, 3.14]

    class asset(LeggedRobotCfg.asset):
        file = '{ROOT_DIR}/resources/titatit/robot.urdf'
        name = 'titatit'
        foot_name = 'leg_4'
        penalize_contacts_on = ['leg_3']
        terminate_after_contacts_on = ['base']
        collapse_fixed_joints = True
        fix_base_link = False
        disable_gravity = False
        default_dof_drive_mode = 3
        self_collisions = 0  # 0 enables self collisions
        replace_cylinder_with_capsule = False
        flip_visual_attachments = False
        density = 0.001
        angular_damping = 0.0
        linear_damping = 0.0
        max_angular_velocity = 1000.0
        max_linear_velocity = 1000.0
        armature = 0.0
        thickness = 0.01

    class rewards(LeggedRobotCfg.rewards):
        base_height_target = 0.43
        gait_frequency = 2.0  # Hz
        max_contact_force = 700.0
        only_positive_rewards = True
        tracking_sigma = 0.25
        soft_dof_pos_limit = 0.9
        soft_dof_vel_limit = 1.0
        soft_torque_limit = 1.0

        class scales:
            tracking_lin_vel = 1.0
            tracking_ang_vel = 0.8
            lin_vel_z = -2.0
            ang_vel_xy = -0.05
            orientation = -0.3
            base_height = -10.0
            torques = 0.0
            powers = -3e-05
            dof_vel = -0.0
            dof_acc = -2.5e-07
            action_rate = -0.015
            action_smoothness = -0.003
            collision = -1
            dof_pos_limits = 0.0
            torque_limits = -0.0
            termination = -0.0
            feet_air_time = 0.0
            stumble = -0.05
            stand_still = -0.0
            feet_contact_forces = -0.0
            foot_mirror = -0.02
            com_feet_contact = 0.5
            too_much_air = -2
            phase_contact = -1
            square_feet_contact_forces = -1e-05
            hip_target_error = -0.5

    class costs(LeggedRobotCfg.costs):
        num_costs = 3

        class scales:
            pos_limit = 0.1
            torque_limit = 0.1
            dof_vel_limits = 0.1

        class d_values:
            pos_limit = 0.0
            torque_limit = 0.0
            dof_vel_limits = 0.0

    class domain_rand(LeggedRobotCfg.domain_rand):
        randomize_friction = True
        friction_range = [0.2, 1.4]
        randomize_restitution = False
        restitution_range = [0.0, 1.0]
        randomize_base_mass = True
        added_mass_range = [-1, 3.0]
        randomize_base_com = True
        added_com_range = [-0.05, 0.05]
        push_robots = True
        push_interval_s = 15
        max_push_vel_xy = 1
        randomize_motor = True
        motor_strength_range = [0.9, 1.1]
        randomize_kpkd = True
        kp_range = [0.9, 1.1]
        kd_range = [0.9, 1.1]
        randomize_lag_timesteps = True
        lag_timesteps = 3
        disturbance = True
        disturbance_range = [-30.0, 30.0]
        disturbance_interval = 8

    class terrain(LeggedRobotCfg.terrain):
        mesh_type = 'trimesh'
        curriculum = True
        measure_heights = True
        include_act_obs_pair_buf = False
        horizontal_scale = 0.1
        vertical_scale = 0.005
        border_size = 25
        static_friction = 1.0
        dynamic_friction = 1.0
        restitution = 0.0
        measured_points_x = [-0.8, -0.7, -0.6, -0.5, -0.4, -0.3, -0.2, -0.1, 0.0,
                             0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
        measured_points_y = [-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
        selected = False
        terrain_kwargs = None
        max_init_terrain_level = 5
        terrain_length = 8.0
        terrain_width = 8.0
        num_rows = 10
        num_cols = 20
        terrain_proportions = [0.1, 0.1, 0.35, 0.25, 0.2]  # slope, rough slope, stairs up, stairs down, discrete
        slope_treshold = 0.75
        slope = [0, 0.4]
        step_height = [0.05, 0.23]
        step_width = 0.31
        discrete_obstacles_height = [0.05, 0.25]
        pit_depth = [0.1, 1.0]

    class normalization(LeggedRobotCfg.normalization):
        class obs_scales:
            ang_vel = 0.25
            dof_pos = 1.0
            dof_vel = 0.05
            height_measurements = 5.0
            lin_vel = 2.0
        clip_observations = 100.0
        clip_actions = 100

    class noise(LeggedRobotCfg.noise):
        add_noise = True
        noise_level = 1.0

        class noise_scales:
            ang_vel = 0.2
            contact_states = 0.05
            dof_pos = 0.01
            dof_vel = 1.5
            gravity = 0.05
            height_measurements = 0.02
            lin_vel = 0.1

    class viewer(LeggedRobotCfg.viewer):
        ref_env = 0
        pos = [10, 0, 6]
        lookat = [11.0, 5, 3.0]

    class sim(LeggedRobotCfg.sim):
        dt = 0.005  # seconds
        substeps = 1
        gravity = [0.0, 0.0, -9.81]
        up_axis = 1

        class physx:
            bounce_threshold_velocity = 0.5
            contact_collection = 2
            contact_offset = 0.01
            default_buffer_size_multiplier = 5
            max_depenetration_velocity = 1.0
            max_gpu_contact_pairs = 2 ** 23
            num_position_iterations = 4
            num_threads = 10
            num_velocity_iterations = 0
            rest_offset = 0.0
            solver_type = 1


class TitatitRoughCfg_Play(TitatitRoughCfg):
    class env(TitatitRoughCfg.env):
        num_envs = 1

    class terrain(TitatitRoughCfg.terrain):
        curriculum = False
        num_rows = 5
        num_cols = 5

    class noise(TitatitRoughCfg.noise):
        add_noise = False

    class domain_rand(TitatitRoughCfg.domain_rand):
        randomize_friction = False
        randomize_base_mass = False
        randomize_base_com = False
        push_robots = False
        randomize_motor = False
        randomize_kpkd = False
        randomize_lag_timesteps = False
        disturbance = False


class TitatitRoughCfgPPO(LeggedRobotCfgPPO):
    seed = 1
    runner_class_name = 'OnPolicyRunner'

    class algorithm(LeggedRobotCfgPPO.algorithm):
        entropy_coef = 0.01
        learning_rate = 0.001
        max_grad_norm = 0.01
        num_learning_epochs = 5
        num_mini_batches = 4
        cost_value_loss_coef = 0.1
        cost_viol_loss_coef = 0.1
        value_loss_coef = 1.0
        use_clipped_value_loss = True
        clip_param = 0.2
        schedule = 'adaptive'
        gamma = 0.99
        lam = 0.95
        desired_kl = 0.01
        dagger_update_freq = 20
        priv_reg_coef_schedual = [0, 0.1, 2000, 3000]
        priv_reg_coef_schedual_resume = [0, 0.1, 0, 1]

    class policy(LeggedRobotCfgPPO.policy):
        init_noise_std = 1.0
        continue_from_last_std = True
        scan_encoder_dims = [128, 64, 32]
        actor_hidden_dims = [512, 256, 128]
        critic_hidden_dims = [512, 256, 128]
        priv_encoder_dims = []
        activation = 'elu'
        rnn_type = 'lstm'
        rnn_hidden_size = 512
        rnn_num_layers = 1
        tanh_encoder_output = False
        num_costs = 3
        teacher_act = True
        imi_flag = True

    class runner(LeggedRobotCfgPPO.runner):
        experiment_name = 'titatit_rough'
        run_name = ''
        policy_class_name = 'ActorCriticBarlowTwins'
        runner_class_name = 'OnConstraintPolicyRunner'
        algorithm_class_name = 'NP3O'
        max_iterations = 15000
        num_steps_per_env = 24
        save_interval = 100
        resume = False
        resume_path = ''
        load_run = -1
        checkpoint = -1
