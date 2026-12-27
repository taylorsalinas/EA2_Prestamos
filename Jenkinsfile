pipeline {
    agent any
    options { disableConcurrentBuilds() }
    environment {
        CHECKPOINT_DISABLE = '1'
        TF_VAR_aws_endpoint = 'http://host.docker.internal:4566'
    }
    stages {
        stage('Tests') { steps { sh 'python3 -m unittest discover -s tests -v' } }
        stage('Paquete') { steps { sh 'python3 scripts/package.py' } }
        stage('Emulador') {
            steps {
                sh 'docker compose down -v --remove-orphans'
                sh 'docker compose up -d floci'
                sleep 15
            }
        }
        stage('Terraform') {
            steps {
                sh 'terraform -chdir=infra init'
                sh 'terraform -chdir=infra validate'
                sh 'terraform -chdir=infra plan -out=tfplan'
                sh 'terraform -chdir=infra apply tfplan'
            }
        }
        stage('Docker') {
            steps {
                sh 'python3 scripts/write_env.py'
                sh 'docker compose up -d --build frontend'
            }
        }
        stage('Smoke') { steps { sh 'python3 scripts/smoke.py http://host.docker.internal:8080/api' } }
    }
    post {
        success { archiveArtifacts artifacts: 'dist/lambda.zip', fingerprint: true }
        always { sh 'docker compose logs --no-color' }
    }
}