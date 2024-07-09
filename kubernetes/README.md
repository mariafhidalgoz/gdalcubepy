

```shell
kubectl apply -f ./kubernetes/broker-message/redis-pod.yaml -n datacubepy
kubectl apply -f ./kubernetes/broker-message/redis-service.yaml -n datacubepy
```


1. Processing data.

```shell
kubectl apply -f ./kubernetes/worker/process-chunks.yaml -n datacubepy   
```


1. Start processing data. This creates a new task to send data by chunks.

```shell
kubectl apply -f ./kubernetes/producer/send-task.yaml -n datacubepy
```
python datacube/distributed_system/publisher.py --size=128


kubectl apply -f ./kubernetes/broker-message/redis-pod.yaml -n datacubepy
kubectl apply -f ./kubernetes/worker/process-chunks.yaml -n datacubepy

Sending messages from kubernetes pod
kubectl apply -f ./kubernetes/producer/send-task.yaml -n datacubepy

kubectl exec -it gdalcubepy-send-chunks-xtrvr -n datacubepy -- bash
python datacube/distributed_system/publisher.py --size_time=16 --size_x=128 --size_y=128


kubectl apply -f ./kubernetes/jupyter/notebook.yaml -n datacubepy
kubectl apply -f ./kubernetes/jupyter/notebook-service.yaml -n datacubepy

kubectl delete -f ./kubernetes/broker-message/redis-pod.yaml -n datacubepy
kubectl delete -f ./kubernetes/worker/process-chunks.yaml -n datacubepy
kubectl delete -f ./kubernetes/producer/send-task.yaml -n datacubepy
kubectl delete -f ./kubernetes/jupyter/notebook.yaml -n datacubepy


kubectl apply -f ./kubernetes/broker-message/redis-pod.yaml -n datacubepy
kubectl apply -f ./kubernetes/broker-message-merge/redis-pod.yaml -n datacubepy
kubectl apply -f ./kubernetes/worker/process-chunks.yaml -n datacubepy
kubectl apply -f ./kubernetes/worker/merge-chunks.yaml -n datacubepy
kubectl apply -f ./kubernetes/producer/send-task.yaml -n datacubepy

kubectl delete -f ./kubernetes/broker-message/redis-pod.yaml -n datacubepy
kubectl delete -f ./kubernetes/broker-message-merge/redis-pod.yaml -n datacubepy
kubectl delete -f ./kubernetes/worker/process-chunks.yaml -n datacubepy
kubectl delete -f ./kubernetes/worker/merge-chunks.yaml -n datacubepy
kubectl delete -f ./kubernetes/producer/send-task.yaml -n datacubepy
