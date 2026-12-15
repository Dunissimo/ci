pipeline {
    agent { label 'ci-lab-linux' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 25, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '15'))
    }
    parameters {
        string(name: 'LAB_ID', defaultValue: 'student01',
               description: 'Уникальный ID стенда; латиница, цифры, дефис')
        string(name: 'STAGE_PORT', defaultValue: '18080',
               description: 'Уникальный staging-порт на агенте')
        string(name: 'PROD_PORT', defaultValue: '18081',
               description: 'Уникальный production-порт на агенте')
        booleanParam(name: 'INJECT_PROD_FAILURE', defaultValue: false,
                     description: 'Учебный отказ readiness после поставки')
    }
    triggers { pollSCM('H/2 * * * *') }
    stages {
        stage('Checkout and preflight') {
            steps {
                deleteDir()
                checkout scm
                sh 'python3 scripts/preflight.py'
                sh 'dotnet --info; python3 --version; docker version'
                script {
                    env.REVISION = sh(script: 'git rev-parse HEAD',
                                      returnStdout: true).trim()
                    env.IMAGE_TAG = "ci-lab-${params.LAB_ID}:${env.BUILD_NUMBER}-${env.REVISION.take(12)}"
                }
            }
        }
        stage('Restore') {
            steps {
                sh 'dotnet restore Web/Web.csproj --locked-mode'
                sh 'dotnet restore Tests/Tests.csproj --locked-mode'
                sh 'dotnet restore ApiTests/ApiTests.csproj --locked-mode'
            }
        }
        stage('Build') {
            steps {
                sh 'dotnet build Web/Web.csproj -c Release --no-restore'
                sh 'dotnet build Tests/Tests.csproj -c Release --no-restore'
                sh 'dotnet build ApiTests/ApiTests.csproj -c Release --no-restore'
            }
        }
        stage('NUnit') {
            steps {
                sh 'dotnet test Tests/Tests.csproj -c Release --no-build --no-restore --logger "trx;LogFileName=unit.trx" --results-directory out/tests'
            }
        }
        stage('Package') {
            steps {
                sh 'python3 scripts/package.py'
                sh 'docker build --label org.opencontainers.image.revision="$REVISION" -t "$IMAGE_TAG" .'
                script {
                    env.IMAGE_ID = sh(script: 'docker image inspect "$IMAGE_TAG" --format "{{.Id}}"',
                                     returnStdout: true).trim()
                    writeFile file: 'out/image-id.txt', text: env.IMAGE_ID + '\n'
                }
            }
        }
        stage('Staging') {
            steps {
                sh 'python3 scripts/deploy.py stage "$IMAGE_ID" "$REVISION"'
                sh 'cp out/deployment.json out/staging.json'
            }
        }
        stage('API') {
            steps {
                sh 'dotnet test ApiTests/ApiTests.csproj -c Release --no-build --no-restore --logger "trx;LogFileName=api.trx" --results-directory out/api-tests'
            }
        }
        stage('Approval') {
            when { branch 'main' }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    input message: "Поставить ${env.REVISION} (${env.IMAGE_ID}) на УЧЕБНЫЙ production?",
                          ok: 'Подтверждаю'
                }
            }
        }
        stage('Production') {
            when { branch 'main' }
            steps {
                sh 'python3 scripts/deploy.py production "$IMAGE_ID" "$REVISION"'
            }
        }
    }
    post {
        always {
            sh '''mkdir -p out/logs
                docker logs "$LAB_ID-stage" > out/logs/stage.log 2>&1 || true
                docker logs "$LAB_ID-prod" > out/logs/prod.log 2>&1 || true
            '''
            archiveArtifacts artifacts: 'out/**',
                             allowEmptyArchive: true, fingerprint: true
        }
    }
}
