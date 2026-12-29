pipeline {
    agent any
    options {
        timestamps()
        timeout(time: 10, unit: 'MINUTES')
        disableConcurrentBuilds()
    }
    stages {
        stage('Validate and test') {
            steps {
                sh 'python3 -m unittest discover -s tests -p "test_*.py" -v'
                sh 'node --test tests/checklist.test.js'
            }
        }
        stage('Package static artifact') {
            steps {
                sh 'python3 scripts/build.py'
            }
        }
        stage('Local HTTP smoke test') {
            steps {
                sh 'python3 scripts/smoke.py'
            }
        }
    }
    post {
        success {
            archiveArtifacts artifacts: 'dist/**', fingerprint: true, allowEmptyArchive: false
        }
    }
}
