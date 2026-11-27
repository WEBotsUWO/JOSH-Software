#Imports
from __future__ import annotations

import math
import torch
from typing import TYPE_CHECKING

from isaaclabs.assets import Articulation
from isaaclabs.managers import SceneEntityCfg
from isaaclabs.sensors import ContactSensor

if TYPE_CHECKING:
    from isaaclabs.envs import ManagerBasedRLEnv
    
def upright_oritentation(
    env: ManagerBasedRLEnv,
    std: float = math.sin(math.radians(15.0)),
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor: