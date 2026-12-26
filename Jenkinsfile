pipeline {
    agent any
    // environment {
    //     DOCKER_HUB_REPO = "vasavi2002/study-buddy-ai"
    //     DOCKER_HUB_CREDENTIALS_ID = "dockerhub-token"
    // }
    stages {
        stage('Checkout GitHub') {
            steps {
                echo 'Checking out code from GitHub...'
                checkout scmGit(branches: [[name: '*/main']], extensions: [], userRemoteConfigs: [[credentialsId: 'github-token', url: 'https://github.com/vasavikandala/study-buddy-ai.git']])
            }
        }
//         stage('Build Docker Image') {
//             steps {
//                 script {
//                     echo 'Building Docker image...'
//                     dockerImage = docker.build("${DOCKER_HUB_REPO}:latest")
//                 }
//             }
//         }
//         stage('Push Image to DockerHub') {
//             steps {
//                 script {
//                     echo 'Pushing Docker image to DockerHub...'
//                     docker.withRegistry('https://index.docker.io/v1/', "${DOCKER_HUB_CREDENTIALS_ID}") {
//                         dockerImage.push('latest')
//                     }
//                 }
//             }
//         }
//         stage('Install Kubectl & ArgoCD CLI Setup') {
//             steps {
//                 sh '''
//                     echo 'Installing kubectl & ArgoCD CLI...'
//                     curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
//                     chmod +x kubectl
//                     mv kubectl /usr/local/bin/kubectl
//                     curl -sSL -o /usr/local/bin/argocd https://github.com/argoproj/argo-cd/releases/latest/download/argocd-linux-amd64
//                     chmod +x /usr/local/bin/argocd
//                 '''
//             }
//         }
//         stage('Apply Kubernetes & Sync App with ArgoCD') {
//             steps {
//                 script {
//                     withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG_FILE')]) {
//                         sh '''
//                             export KUBECONFIG="$KUBECONFIG_FILE"
//                             kubectl apply -f manifests/deployment.yaml
//                             kubectl apply -f manifests/service.yaml
//                             ARGOCD_PASS=$(kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d)
//                             argocd login 104.197.241.164:31704 --username admin --password "$ARGOCD_PASS" --insecure
//                             argocd app sync gitopsapp
//                         '''
//                     }
//                 }
//             }
//         }
//     }
// }