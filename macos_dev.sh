#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="${JOSH_REPO_DIR:-$HOME/JOSH-Software}"
cd "$REPO_DIR"

COMPOSE_FILES=(-f compose.yaml)
if [ -f "${SCRIPT_DIR}/compose.macos.yaml" ]; then
  COMPOSE_FILES+=(-f "${SCRIPT_DIR}/compose.macos.yaml")
elif [ -f "${REPO_DIR}/compose.macos.yaml" ]; then
  COMPOSE_FILES+=(-f "${REPO_DIR}/compose.macos.yaml")
fi

GZLAUNCH_FUNC='gzlaunch() { local w="${1:-shapes.sdf}"; if [ -f "$w" ]; then w="$(realpath "$w")"; elif [ -f "/home/ros/ws/src/humanoid_planning/worlds/$w" ]; then w="/home/ros/ws/src/humanoid_planning/worlds/$w"; fi; ros2 launch ros_gz_sim gz_sim.launch.py gz_args:="-r ${w}"; }'
RAVOIDER_ALIAS='alias ravoider='\''source /home/ros/ws/install/setup.bash && python3 /home/ros/ws/roundabout_avoider.py'\'''

docker compose "${COMPOSE_FILES[@]}" run --rm dev bash -lc '
  grep -qxF "alias cls='\''clear'\''" ~/.bashrc || echo "alias cls='\''clear'\''" >> ~/.bashrc
  grep -qxF "'"${GZLAUNCH_FUNC}"'" ~/.bashrc || echo "'"${GZLAUNCH_FUNC}"'" >> ~/.bashrc
  grep -qxF "'"${RAVOIDER_ALIAS}"'" ~/.bashrc || echo "'"${RAVOIDER_ALIAS}"'" >> ~/.bashrc

  if declare -F cb >/dev/null 2>&1 || alias cb >/dev/null 2>&1; then
    cb
  else
    colcon build --symlink-install && source install/setup.bash
  fi
  exec bash -i
'
