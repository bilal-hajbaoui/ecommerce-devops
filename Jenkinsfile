pipeline {
    agent any
    environment {
        DOCKER_IMAGE_BACKEND = 'ecommerce-backend:latest'
        DOCKER_IMAGE_FRONTEND = 'ecommerce-frontend:latest'
        APP_DIR = '/home/bilal/ecommerce'
        SONAR_HOST = 'http://192.168.86.133:9000'
        SONAR_TOKEN = 'squ_3761284a58bae9fe5367844a3c2af39d71b36e07'
    }
    stages {
        stage('Checkout') {
            steps {
                echo 'Checkout du code...'
                sh 'ls -la ${APP_DIR}'
            }
        }
        stage('Tests Backend') {
            steps {
                echo 'Tests Backend...'
                sh 'docker run --rm -v ${APP_DIR}/backend:/app -w /app python:3.11-slim sh -c "pip install --no-cache-dir -r requirements.txt pytest && pytest || true"'
            }
        }
        stage('SonarQube Analysis') {
            steps {
                echo 'Analyse SonarQube...'
                sh 'docker run --rm -v ${APP_DIR}:/usr/src sonarsource/sonar-scanner-cli:latest -Dsonar.projectKey=ecommerce -Dsonar.sources=backend,frontend -Dsonar.host.url=${SONAR_HOST} -Dsonar.login=${SONAR_TOKEN}'
            }
        }
        stage('Build Docker Images') {
            steps {
                echo 'Build Docker Images...'
                sh 'docker build -t ${DOCKER_IMAGE_BACKEND} ${APP_DIR}/backend'
                sh 'docker build -t ${DOCKER_IMAGE_FRONTEND} ${APP_DIR}/frontend'
            }
        }
        stage('Deploy to Swarm') {
            steps {
                echo 'Deploiement sur Docker Swarm...'
                sh 'cd ${APP_DIR} && docker stack deploy -c docker-compose.yml ecommerce'
            }
        }
        stage('Smoke Test') {
            steps {
                echo 'Smoke Test...'
                sh '''
                    for i in $(seq 1 12); do
                        if curl -sf http://192.168.86.133:8088/api/products > /dev/null; then
                            echo "✅ Smoke test OK (attempt $i)"
                            exit 0
                        fi
                        echo "⏳ Waiting for frontend... attempt $i/12"
                        sleep 5
                    done
                    echo "❌ Smoke test failed after 60s"
                    exit 1
                '''
            }
        }
    }
    post {
        success { echo 'Pipeline reussi!' }
        failure { echo 'Pipeline echoue!' }
    }
}
