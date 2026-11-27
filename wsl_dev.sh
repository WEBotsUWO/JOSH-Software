#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/JOSH-Software"

docker compose -f compose.yaml -f compose.wsl.yaml run --rm dev bash -lc '
  grep -qxF "alias cls='\''clear'\''" ~/.bashrc || echo "alias cls='\''clear'\''" >> ~/.bashrc
  grep -qxF "alias rlaunch='\''source /home/ros/ws/install/setup.bash && cd /home/ros/ws/src/humanoid_planning/worlds/ && ros2 launch mvsim launch_world.launch.py world_file:=test_roundabout.world.xml use_rviz:=False'\''" ~/.bashrc || \
    echo "alias rlaunch='\''source /home/ros/ws/install/setup.bash && cd /home/ros/ws/src/humanoid_planning/worlds/ && ros2 launch mvsim launch_world.launch.py world_file:=test_roundabout.world.xml use_rviz:=False'\''" >> ~/.bashrc
  grep -qxF "alias ravoider='\''source /home/ros/ws/install/setup.bash && python3 /home/ros/ws/roundabout_avoider.py'\''" ~/.bashrc || \
    echo "alias ravoider='\''source /home/ros/ws/install/setup.bash && python3 /home/ros/ws/src/humanoid_planning/worlds/roundabout_avoider.py'\''" >> ~/.bashrc

  if declare -F cb >/dev/null 2>&1 || alias cb >/dev/null 2>&1; then
    cb
  else
    colcon build --symlink-install && source install/setup.bash
  fi
  exec bash -i
'
