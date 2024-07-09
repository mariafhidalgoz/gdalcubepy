# Jupyter

Build the image to process data cubes and update it in Docker Hub
```shell
/bin/bash ./publisher/build.sh
```
https://hub.docker.com/

Run jupyther locally
```shell
docker run -p 8888:8888 mafehiza/datacubepy-jupyter
```

Open Notebook in jupyter
```text
Jupyter/Process data cubes in python.ipynb
```

# From Kubernetes

Run app and service
```shell
kubectl apply -f ./kubernetes/jupyter/notebook.yaml -n datacubepy
```

Prot forward
```shell
kubectl -n datacubepy port-forward pod/gdalcubepy-jupyter-sgjhh 8888:8888
```

Check the logs to copy the Jupyter token
```shell
kubectl logs gdalcubepy-jupyter-sgjhh -n datacubepy -f
```

Play with the notebooks
