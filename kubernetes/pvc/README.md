

```shell
kubectl apply -f ./kubernetes/pvc/pv-volume.yaml -n datacubepy
```

```shell
kubectl apply -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```


```shell
kubectl apply -f ./kubernetes/pvc/pv.yaml -n datacubepy
```

```shell
kubectl delete -f ./kubernetes/pvc/pv.yaml -n datacubepy
```


```shell
kubectl delete -f ./kubernetes/pvc/pv-volume.yaml -n datacubepy
kubectl delete -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```


```shell
kubectl apply -f ./kubernetes/pvc/pv-pod.yaml -n datacubepy
```