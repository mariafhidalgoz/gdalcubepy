#!/bin/bash

docker login
docker build --tag mafehiza/datacubepy-lib . -f Dockerfile
docker push mafehiza/datacubepy-lib