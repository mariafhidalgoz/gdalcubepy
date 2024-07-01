#!/bin/bash

docker login
docker build --tag mafehiza/datacubepy-jupyter . -f DockerfileJupyter
docker push mafehiza/datacubepy-jupyter