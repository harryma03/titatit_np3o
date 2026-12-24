from utils.task_registry import task_registry
from .titatit import TitatitFlat, TitatitRough
from .titatit_flat_config import TitatitFlatCfg, TitatitFlatCfg_Play, TitatitFlatCfgPPO
from .titatit_rough_config import TitatitRoughCfg, TitatitRoughCfg_Play, TitatitRoughCfgPPO

task_registry.register('titatit_flat', TitatitFlat, TitatitFlatCfg(), TitatitFlatCfgPPO())
task_registry.register('titatit_flat_play', TitatitFlat, TitatitFlatCfg_Play(), TitatitFlatCfgPPO())
task_registry.register('titatit_rough', TitatitRough, TitatitRoughCfg(), TitatitRoughCfgPPO())
task_registry.register('titatit_rough_play', TitatitRough, TitatitRoughCfg_Play(), TitatitRoughCfgPPO())
