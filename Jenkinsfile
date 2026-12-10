// Declarative Jenkins pipeline: lint -> test -> build image -> smoke test.
// Requires a Jenkins agent with Docker available and the JUnit + Cobertura/Coverage plugins.
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        IMAGE_NAME = 'pw-analyzer'
        IMAGE_TAG  = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '. .venv/bin/activate && flake8 pwcheck tests'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml \
                           --cov=pwcheck --cov-report=xml:reports/coverage.xml \
                           --cov-fail-under=85
                '''
            }
            post {
                always {
                    junit 'reports/junit.xml'
                    archiveArtifacts artifacts: 'reports/*.xml', allowEmptyArchive: true
                }
            }
        }

        stage('Build Image') {
            steps {
                sh 'docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .'
            }
        }

        stage('Smoke Test Image') {
            steps {
                // Exit code 0 means the containerized CLI rated this password as fair or better.
                sh 'docker run --rm ${IMAGE_NAME}:${IMAGE_TAG} --password "k9#Lm2$vXq8!Rt5@"'
            }
        }
    }

    post {
        success { echo 'Pipeline passed.' }
        failure { echo 'Pipeline failed. Check the stage logs above.' }
        cleanup { sh 'docker image rm ${IMAGE_NAME}:${IMAGE_TAG} || true' }
    }
}
