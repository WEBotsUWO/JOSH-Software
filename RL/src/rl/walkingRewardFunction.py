"""JOSH walking reward terms for NVIDIA Isaac Lab 2.3.x (manager-based RL).

Implements the proposed reward:

    R_walk = 3 * R_velocity + 1 * R_yaw
             - 2 * P_orientation - 1 * P_vertical
             - 0.5 * P_rotation + 0.5 * R_gait
             - 0.2 * P_slip - 0.01 * P_action

The recommended integration is JoshWalkingRewardsCfg, which registers each
term separately for easier logging and tuning. A combined walking_reward()
function is also included for direct evaluation; do NOT register both.

Before use:
  1. Replace LEFT_FOOT_LINK and RIGHT_FOOT_LINK with JOSH's actual rigid
     body names (not joint names).
  2. Register a robot articulation named 'robot', a contact sensor named
     'contact_forces' with track_air_time=True and history_length>=1,
     and a 'base_velocity' command with [vx, vy, yaw_rate].
  3. Configure fall termination and actuator safety limits separately.

Each term returns shape (num_envs,). The Isaac Lab RewardManager multiplies
configured weights by the environment step duration automatically.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import torch

from isaaclab.assets import Articulation
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.sensors import ContactSensor
from isaaclab.utils import configclass
from isaaclab.utils.math import quat_apply_inverse, yaw_quat

if TYPE_CHECKING:
    from isaaclab.envs import ManagerBasedRLEnv


# TODO: Replace these with the actual JOSH foot RIGID-BODY/LINK names.
# These are *not* joint names. The order must be left foot, right foot.
FOOT_LINKS = ["LEFT_FOOT_LINK", "RIGHT_FOOT_LINK"]


def velocity_tracking(
    env: ManagerBasedRLEnv,
    command_name: str = "base_velocity",
    std: float = 0.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """R_velocity = exp(-||v_xy_actual - v_xy_command||^2 / std^2).

    The commanded vx, vy are in a gravity-aligned, heading-relative frame.
    Convert world-frame velocity into that frame before comparing.
    """
    asset: Articulation = env.scene[asset_cfg.name]
    command = env.command_manager.get_command(command_name)

    v_heading = quat_apply_inverse(
        yaw_quat(asset.data.root_quat_w), asset.data.root_lin_vel_w
    )
    error_sq = torch.sum((v_heading[:, :2] - command[:, :2]) ** 2, dim=1)
    return torch.exp(-error_sq / (std**2))


def yaw_tracking(
    env: ManagerBasedRLEnv,
    command_name: str = "base_velocity",
    std: float = 0.5,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """R_yaw = exp(-(omega_z_actual - omega_z_command)^2 / std^2)."""
    asset: Articulation = env.scene[asset_cfg.name]
    command = env.command_manager.get_command(command_name)
    error_sq = (asset.data.root_ang_vel_w[:, 2] - command[:, 2]) ** 2
    return torch.exp(-error_sq / (std**2))


def orientation_penalty(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
) -> torch.Tensor:
    """P_orientation = g_x^2 + g_y^2, for unit projected gravity in base frame.

    This is a nonnegative penalty, not the positive upright_orientation()
    reward used by the standalone standing controller.
    """
    asset: Articulation = env.scene[asset_cfg.name]
    g_b = asset.data.projected_gravity_b
    return torch.sum(g_b[:, :2] ** 2, dim=1)


def vertical_velocity_penalty(