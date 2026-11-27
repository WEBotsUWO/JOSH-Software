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
    
def upright_orientation(
    #Implements the upright orientation reward R_upr = clip(-g_z, 0, 1)exp(-(g_x^2 + g_y^2)/sigma_u^2)
    env: ManagerBasedRLEnv,
    std: float = math.sin(math.radians(15.0)), # defining tilt tolerance
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"), # locates robot entity, name has to change to what we actually call it
) -> torch.Tensor: 
    asset: Articulation = env.scene[asset_cfg.name] #stores "robot"'s articulation object 
    g_b = asset.data.projected_gravity_b #extracts normalized gravity vector
    
    upright_gate = torch.clamp(-g_b[:, 2], min = 0.0, max = 1.0) # implements clip part of equation
    tilt_sq = torch.square(g_b[:, 0]) + torch.square(g_b[:, 1]) # implements the tilt part of the equation
    return upright_gate * torch.exp(-tilt_sq / (std**2)) # returns the full equation as a single vector