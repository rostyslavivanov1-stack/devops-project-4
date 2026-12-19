pipeline {
    agent any
    environment {
        TAG = "${env.BRANCH_NAME}-${env.BUILD_NUMBER}"
        IMAGE_NAME = "ml-app"
        CONTAINER_NAME = "ml-app-prod"
        HOST_MODEL_DIR = "/opt/mlops/models/${TAG}"
        ACCURACY_THRESHOLD = "0.90"
    }

    stages {
        stage("Build & Test (CI)") {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${TAG} -t ${IMAGE_NAME}:latest ."
                sh "docker run --rm ${IMAGE_NAME}:${TAG} pytest test_app.py"
            }
        }

        stage("Train Model (CT)") {
            steps {
                sh '''
                    mkdir -p ${HOST_MODEL_DIR}
                    docker run --rm \
                      -v ${HOST_MODEL_DIR}:/model \
                      -e MODEL_DIR=/model \
                      ${IMAGE_NAME}:${TAG} \
                      python train_app.py
                '''
            }
        }

        stage("Quality Gate") {
            steps {
                sh '''
                    docker run --rm \
                    -v ${HOST_MODEL_DIR}:/model:ro \
                    -e MODEL_DIR=/model \
                    -e ACCURACY_THRESHOLD=${ACCURACY_THRESHOLD} \
                    ${IMAGE_NAME}:${TAG} \
                    python quality_gate.py
                '''
            }
        }

        stage("Deploy (CD)") {
            steps {
                sh '''
                    docker stop ${CONTAINER_NAME} || true
                    docker rm ${CONTAINER_NAME} || true
                    docker run -d --name ${CONTAINER_NAME} \
                      -p 8001:8000 \
                      -v ${HOST_MODEL_DIR}:/model:ro \
                      -e MODEL_DIR=/model \
                      ${IMAGE_NAME}:${TAG}
                '''
            }
        }
    }
}