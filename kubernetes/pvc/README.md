
Use `storageClassName: standard` for local.
```shell
kubectl apply -f ./kubernetes/pvc/pv-volume.yaml -n datacubepy
```
```shell
kubectl apply -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```

```shell
kubectl delete -f ./kubernetes/pvc/pv-volume.yaml -n datacubepy
kubectl delete -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```

For Uni server, only use pc-claim
```shell
kubectl apply -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```
```shell
kubectl delete -f ./kubernetes/pvc/pv-claim.yaml -n datacubepy
```
