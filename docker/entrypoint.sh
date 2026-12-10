#!/usr/bin/env bash
# Source ROS and the workspace overlay (if it has been built), then run the command.
set -e

source "/opt/ros/${ROS_DISTRO}/setup.bash"
if [ -f /ws/install/setup.bash ]; then
    source /ws/install/setup.bash
fi

exec "$@"