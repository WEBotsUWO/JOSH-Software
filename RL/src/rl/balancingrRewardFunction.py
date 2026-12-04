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
    # Implements the upright orientation reward R_upr = clip(-g_z, 0, 1)exp(-(g_x^2 + g_y^2)/sigma_u^2)
    env: ManagerBasedRLEnv,
    std: float = math.sin(math.radians(15.0)), # defining tilt tolerance
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"), # locates robot entity, name has to change to what we actually call it
) -> torch.Tensor: 
    asset: Articulation = env.scene[asset_cfg.name] #stores "robot"'s articulation object 
    g_b = asset.data.projected_gravity_b #extracts normalized gravity vector
    
    upright_gate = torch.clamp(-g_b[:, 2], min = 0.0, max = 1.0) # implements clip part of equation
    tilt_sq = torch.square(g_b[:, 0]) + torch.square(g_b[:, 1]) # implements the tilt part of the equation
    return upright_gate * torch.exp(-tilt_sq / (std**2)) # returns the full equation as a single vector

def standing_height(
    # Implements the standing position height reward R_height = exp(-(h-h*)^2/sigma_h^2)
    env: ManagerBasedRLEnv,
    std: float = 0.08,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    asset: Articulation = env.scene[asset_cfg.name] #stores robot's articulation object to retrieve data
    height = asset.data.root_pos_w[:, 2] # getting the root link height
    target_height: float = 0.72 # h* is a value we need measured from the robot

    height_diff_squared = torch.square(height-target_height) # computes the squared difference between h and h*
    return torch.exp(-height_diff_squared/std**2) # returns the full equation as a vector

def stability(
    # Implements the stability reward R_stability = exp(-||v||/sigma_v^2 - ||w||/sigma_w^2)
    env: ManagerBasedRLEnv,
    std_v = 0.15,
    std_w = 0.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    asset: Articulation = env.scene[asset_cfg.name]
    lin_vel = torch.norm(asset.data.root_lin_vel_b, dim = 1) # gets overall linear velocity
    ang_vel = torch.norm(asset.data.root_ang_vel_b, dim = 1) # gets overall angular velocity
    
    return torch.exp(-torch.square(lin_vel)/std_v**2 - torch.square(ang_vel)/std_w**2)
    
