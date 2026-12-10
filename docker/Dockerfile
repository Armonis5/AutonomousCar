# syntax=docker/dockerfile:1.7
#
# One Dockerfile, two targets built from the same base layer:
#   sim : desktop development image (Gazebo Harmonic, RViz2, teleop, ...)
#   hw  : lean runtime image for the Raspberry Pi 3B+ (needs a 64-bit OS)

ARG ROS_DISTRO=jazzy

############################################################
# base: everything shared between simulation and hardware
############################################################
FROM ros:${ROS_DISTRO}-ros-base AS base
ARG ROS_DISTRO
ARG HOST_UID=1000
ARG HOST_GID=1000

ENV DEBIAN_FRONTEND=noninteractive \
    ROS_DISTRO=${ROS_DISTRO} \
    RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \
    RCUTILS_COLORIZED_OUTPUT=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential git sudo curl nano less \
        python3-pip python3-rosdep python3-colcon-common-extensions python3-vcstool \
        ros-${ROS_DISTRO}-rmw-cyclonedds-cpp \
        ros-${ROS_DISTRO}-xacro \
        ros-${ROS_DISTRO}-robot-state-publisher \
        ros-${ROS_DISTRO}-twist-mux \
        ros-${ROS_DISTRO}-robot-localization \
        ros-${ROS_DISTRO}-tf2-tools \
        ros-${ROS_DISTRO}-ackermann-msgs \
    && rm -rf /var/lib/apt/lists/*


RUN if id ubuntu >/dev/null 2>&1; then userdel -r ubuntu; fi \
 && (getent group ${HOST_GID} >/dev/null || groupadd --gid ${HOST_GID} dev) \
 && useradd --uid ${HOST_UID} --gid ${HOST_GID} -m -s /bin/bash dev \
 && echo "dev ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/dev \
 && chmod 0440 /etc/sudoers.d/dev

RUN [ -f /etc/ros/rosdep/sources.list.d/20-default.list ] || rosdep init

RUN { \
      echo 'source /opt/ros/${ROS_DISTRO}/setup.bash'; \
      echo '[ -f /ws/install/setup.bash ] && source /ws/install/setup.bash'; \
      echo 'source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash 2>/dev/null || true'; \
      echo "alias cb='colcon build --symlink-install'"; \
    } >> /home/dev/.bashrc \
 && chown dev:dev /home/dev/.bashrc

# Non-interactive shells (docker compose exec ... bash -lc '...', used by the
# Makefile) skip ~/.bashrc, so source ROS from /etc/profile.d as well.
RUN { \
      echo '. /opt/ros/${ROS_DISTRO}/setup.bash'; \
      echo '[ -f /ws/install/setup.bash ] && . /ws/install/setup.bash'; \
    } > /etc/profile.d/ros.sh


COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh \
 && mkdir -p /ws && chown dev:dev /ws

WORKDIR /ws
ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]


############################################################
# sim: desktop development image
############################################################
FROM base AS sim
ARG ROS_DISTRO
# Set WITH_NAV=true to also install Nav2 and slam_toolbox (large).
ARG WITH_NAV=false

RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-${ROS_DISTRO}-ros-gz \
        ros-${ROS_DISTRO}-rviz2 \
        ros-${ROS_DISTRO}-rqt-common-plugins \
        ros-${ROS_DISTRO}-teleop-twist-keyboard \
        ros-${ROS_DISTRO}-joint-state-publisher-gui \
        ros-${ROS_DISTRO}-image-transport \
        ros-${ROS_DISTRO}-cv-bridge \
        python3-opencv python3-numpy python3-scipy python3-matplotlib \
        mesa-utils libgl1 libglx-mesa0 libegl1 libgles2 libvulkan1 mesa-vulkan-drivers \
        x11-xserver-utils \
    && rm -rf /var/lib/apt/lists/*

RUN if [ "${WITH_NAV}" = "true" ]; then \
        apt-get update && apt-get install -y --no-install-recommends \
            ros-${ROS_DISTRO}-navigation2 \
            ros-${ROS_DISTRO}-nav2-bringup \
            ros-${ROS_DISTRO}-slam-toolbox \
        && rm -rf /var/lib/apt/lists/*; \
    fi

USER dev


############################################################
# hw: runtime image for the Raspberry Pi
############################################################
FROM base AS hw
ARG ROS_DISTRO

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-serial python3-numpy python3-opencv python3-smbus \
        i2c-tools v4l-utils \
        ros-${ROS_DISTRO}-v4l2-camera \
        ros-${ROS_DISTRO}-image-transport \
        ros-${ROS_DISTRO}-cv-bridge \
    && rm -rf /var/lib/apt/lists/*
# TODO: add the LiDAR, IMU and camera drivers you end up using.

USER dev