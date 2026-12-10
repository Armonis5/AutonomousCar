SHELL := /bin/bash
.DEFAULT_GOAL := help

.PHONY: help env build up down shell xhost deps colcon clean-ws smoke

help: ## show this help
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

# .env is generated once so the container user matches your host user.
.env:
	@printf 'HOST_UID=%s\nHOST_GID=%s\nVIDEO_GID=%s\nRENDER_GID=%s\nROS_DOMAIN_ID=42\n# NVIDIA GPU (needs the NVIDIA Container Toolkit): uncomment\n#COMPOSE_FILE=docker-compose.yml:docker-compose.nvidia.yml\n# Nav2 + slam_toolbox in the image (large): set to true, then make build\n#WITH_NAV=true\n' \
	  "$$(id -u)" "$$(id -g)" "$$(getent group video | cut -d: -f3)" "$$(getent group render | cut -d: -f3)" > .env
	@echo "Created .env (edit it to enable the NVIDIA override)"

env: .env ## create .env if missing

build: .env ## build the sim image
	docker compose build sim

up: .env ## start the sim container in the background
	docker compose up -d sim

down: ## stop and remove the sim container
	docker compose down

shell: ## open a shell in the running container (use several terminals)
	docker compose exec sim bash

xhost: ## allow the container to open windows on your X server
	xhost +SI:localuser:$$(id -un)

deps: ## rosdep: install dependencies of the packages in ws/src
	docker compose exec sim bash -lc 'sudo apt-get update && rosdep update --rosdistro $$ROS_DISTRO && rosdep install --from-paths src --ignore-src -y'

colcon: ## build the workspace (symlink install)
	docker compose exec sim bash -lc 'colcon build --symlink-install'

clean-ws: ## remove build/install/log of the workspace
	rm -rf ws/build ws/install ws/log

smoke: ## open Gazebo with a built-in demo world (checks GUI + GPU)
	docker compose exec sim bash -lc 'gz sim -v 3 shapes.sdf'