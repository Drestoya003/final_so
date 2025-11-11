#!/bin/bash

#1,b) Script en bash que:

# Variables
IMAGE_NAME="lambda-fastapi"
AWS_REGION="us-east-1"
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REPO="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${IMAGE_NAME}"

# Construya la imagen de docker
docker build -t ${IMAGE_NAME} .

# Asigne la etiqueta latest a la imagen 
docker tag ${IMAGE_NAME}:latest ${ECR_REPO}:latest

aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${ECR_REPO}

aws ecr create-repository --repository-name ${IMAGE_NAME} --region ${AWS_REGION} 2>/dev/null || true

# Suba la imagen al container registry de aws 
docker push ${ECR_REPO}:latest