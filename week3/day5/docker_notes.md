# Docker notes, Week 3 Day 5

## Image vs container
- An image is ...
- A container is ...

## Commands I used

| Command | What it does |
|---|---|
| `docker run IMAGE` | Pulls the image if needed, creates a container and starts it |
| `docker run -d` | Runs in the background |
| `docker run -p 8080:80` | Maps host port 8080 to container port 80 |
| `docker run --name NAME` | Names the container |
| `docker run --env-file FILE` | Passes settings from a file as environment variables |
| `docker run --rm` | Deletes the container when it exits |
| `docker ps` / `docker ps -a` | Lists running containers / all containers |
| `docker logs NAME` / `-f` | Shows a container's output / follows it live |
| `docker stop NAME` / `docker start NAME` | Stops / restarts the same container |
| `docker rm NAME` / `-f` | Deletes a stopped container / force-deletes a running one |
| `docker images` | Lists images on this computer |
| `docker build -t NAME .` | Builds an image from the Dockerfile in this folder |
| `docker exec NAME COMMAND` | Runs a command inside a running container |

## My Notes API Dockerfile
- FROM ...
- WORKDIR ...
- COPY requirements.txt first because ...
- CMD uses --host 0.0.0.0 because ...

## What I observed
- Stopping and starting a container kept my notes, but removing it deleted them.
- Rebuilding after a code change reused the cached pip install layer.
- (add your own observation)