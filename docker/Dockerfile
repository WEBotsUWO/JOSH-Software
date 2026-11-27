# Shared ROS 2 Jazzy dev image for the humanoid project.
# Multi-arch: builds on x86_64 laptops/workstations and arm64 (Apple Silicon, Jetson).
FROM osrf/ros:jazzy-desktop AS smoke-test

ARG USERNAME=ros
ARG USER_UID=1000
ARG USER_GID=1000
ENV DEBIAN_FRONTEND=noninteractive

# Ubuntu 24.04 images ship a default "ubuntu" user on UID/GID 1000.
# Remove any existing user/group occupying USER_UID or USER_GID so the dev user
# gets matching ownership for bind-mounted host files.
RUN set -eux; \
    if getent passwd "${USER_UID}" >/dev/null 2>&1; then \
        existing_user="$(getent passwd "${USER_UID}" | cut -d: -f1)"; \
        userdel -r "${existing_user}" 2>/dev/null || userdel "${existing_user}" 2>/dev/null || true; \
    fi; \
    if getent group "${USER_GID}" >/dev/null 2>&1; then \
        existing_group="$(getent group "${USER_GID}" | cut -d: -f1)"; \
        if [ "${existing_group}" != "root" ]; then \
            groupdel "${existing_group}" 2>/dev/null || true; \
        fi; \
    fi; \
    groupadd --gid "${USER_GID}" "${USERNAME}"; \
    useradd --uid "${USER_UID}" --gid "${USER_GID}" -m -s /bin/bash "${USERNAME}"; \
    apt-get update && apt-get install -y --no-install-recommends sudo; \
    echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/${USERNAME}"; \
    chmod 0440 "/etc/sudoers.d/${USERNAME}"; \
    rm -rf /var/lib/apt/lists/*

# Dev tools + what the sub-teams need on day one.
#   can-utils / python3-can : ROS bridge team (CAN telemetry)
#   ros2-control            : low/mid-level control tiers
#   rmw-cyclonedds          : alternative middleware if Fast DDS discovery misbehaves
#   ros-gz                  : Gazebo simulation and ROS 2 bridge packages
RUN apt-get update && apt-get install -y --no-install-recommends \
      git vim nano less bash-completion iputils-ping iproute2 \
      python3-pip python3-colcon-common-extensions python3-rosdep \
      can-utils python3-can \
      ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
      ros-jazzy-rmw-cyclonedds-cpp \
      ros-jazzy-ros-gz \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages --ignore-installed -r /tmp/requirements.txt \
 && rm -f /tmp/requirements.txt

RUN mkdir -p "/home/${USERNAME}/ws/src" \
 && chown -R "${USER_UID}:${USER_GID}" "/home/${USERNAME}"

USER ${USERNAME}
WORKDIR /home/${USERNAME}/ws

RUN rosdep update --rosdistro jazzy \
 && { \
      echo 'source /opt/ros/jazzy/setup.bash'; \
      echo '[ -f ~/ws/install/setup.bash ] && source ~/ws/install/setup.bash'; \
      echo 'source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash 2>/dev/null || true'; \
      echo 'alias cb="cd ~/ws && colcon build --symlink-install && source ~/ws/install/setup.bash"'; \
    } >> "/home/${USERNAME}/.bashrc"

CMD ["bash"]
