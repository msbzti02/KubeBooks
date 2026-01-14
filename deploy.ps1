Write-Host "=== BOOKSTORE Kubernetes Deployment ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
try {
    $k8sVersion = kubectl version --client --short 2>$null
    Write-Host "✓ kubectl installed" -ForegroundColor Green
}
catch {
    Write-Host "✗ kubectl not found. Please install kubectl." -ForegroundColor Red
    exit 1
}

try {
    kubectl cluster-info 2>&1 | Out-Null
    Write-Host "✓ Kubernetes cluster running" -ForegroundColor Green
}
catch {
    Write-Host "✗ Kubernetes not running. Enable it in Docker Desktop." -ForegroundColor Red
    exit 1
}

try {
    docker version 2>&1 | Out-Null
    Write-Host "✓ Docker running" -ForegroundColor Green
}
catch {
    Write-Host "✗ Docker not running. Start Docker Desktop." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 1: Deploying MongoDB ===" -ForegroundColor Cyan
kubectl apply -f kubernetes/mongodb-secret.yaml
kubectl apply -f kubernetes/mongodb-pvc.yaml
kubectl apply -f kubernetes/mongodb-statefulset.yaml
kubectl apply -f kubernetes/mongodb-service.yaml
Write-Host "Waiting for MongoDB to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod/mongodb-0 --timeout=180s
Write-Host ""
Write-Host "=== Step 2: Initializing Database ===" -ForegroundColor Cyan
kubectl cp init-db/init-bookstore.js mongodb-0:/tmp/init-bookstore.js
kubectl exec mongodb-0 -- mongosh -u admin -p admin --authenticationDatabase admin /tmp/init-bookstore.js

Write-Host ""
Write-Host "=== Step 3: Building Flask Docker Image ===" -ForegroundColor Cyan
Set-Location flask-app
docker build -t mdcn1580/bookstore-flask:latest .
Set-Location ..
Write-Host ""
Write-Host "=== Step 4: Pushing to Docker Hub ===" -ForegroundColor Cyan
Write-Host "Please login to Docker Hub if prompted..." -ForegroundColor Yellow
docker push mdcn1580/bookstore-flask:latest

Write-Host ""
Write-Host "=== Step 5: Deploying Flask Application ===" -ForegroundColor Cyan
kubectl apply -f kubernetes/flask-configmap.yaml
kubectl apply -f kubernetes/flask-deployment.yaml
kubectl apply -f kubernetes/flask-service.yaml
Write-Host "Waiting for Flask pods to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app=bookstore-flask --timeout=120s

Write-Host ""
Write-Host "=== Deployment Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Access the application at: http://localhost:30080" -ForegroundColor Cyan
Write-Host ""
kubectl get pods
kubectl get services
