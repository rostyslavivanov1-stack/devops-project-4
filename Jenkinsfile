pipeline {
    agent any
    environment {
        IMAGE_NAME = "ml-app"
        CONTAINER_NAME = "ml-app-prod"
        HOST_MODEL_DIR = "/opt/mlops/models"
    }

    stages {
        stage("Build & Test (CI)") {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ."
                sh "docker run --rm ${IMAGE_NAME}:${BUILD_NUMBER} pytest test_app.py"
            }
        }

        stage("Train Model (CT)") {
            when { branch "main" }
            steps {
                sh '''
                    mkdir -p ${HOST_MODEL_DIR}
                    docker run --rm \
                      -v ${HOST_MODEL_DIR}:/model \
                      -e MODEL_DIR=/model \
                      ${IMAGE_NAME}:${BUILD_NUMBER} \
                      python train_app.py
                '''
            }
        }

        stage("Deploy (CD)") {
            when { branch "main" }
            steps {
                sh '''
                    docker stop ${CONTAINER_NAME} || true
                    docker rm ${CONTAINER_NAME} || true
                    docker run -d --name ${CONTAINER_NAME} \
                      -p 8001:8000 \
                      -v ${HOST_MODEL_DIR}:/model \
                      -e MODEL_DIR=/model \
                      ${IMAGE_NAME}:latest
                '''
            }
        }
    }
}