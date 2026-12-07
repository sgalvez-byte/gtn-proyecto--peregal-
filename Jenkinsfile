// Pipeline del Portafolio académico (Equipo Peregal, caso 01).
// Jenkins corre en Docker en el equipo de un integrante (NO en EC2: el caso exige 0 servidores en AWS).
// Requisitos del agente: python3, cfn-lint y AWS CLI v2 (la imagen de jenkins/ ya los trae).
// Credencial en Jenkins: tipo "Secret file", id "aws-credentials", con el contenido del archivo
// credentials de AWS Academy (aws_access_key_id, aws_secret_access_key, aws_session_token).
pipeline {
  agent any

  parameters {
    choice(name: 'AMBIENTE', choices: ['lab', 'staging', 'prod'], description: 'lab = stack gtn-peregal (demo). staging/prod = mismo template, distinto parámetro (reto extra)')
    choice(name: 'USAR_CLOUDFRONT', choices: ['false', 'true'], description: 'false en AWS Academy (CloudFront bloqueado); true en una cuenta con permisos')
  }

  environment {
    AWS_DEFAULT_REGION = 'us-east-1'
    EQUIPO = 'peregal'
    // Se copian los parámetros a variables propias: en el primer build Jenkins aún no los expone como variables de entorno
    AMB    = "${params.AMBIENTE ?: 'lab'}"
    USAR_CF = "${params.USAR_CLOUDFRONT ?: 'false'}"
    STACK  = "${(params.AMBIENTE ?: 'lab') == 'lab' ? 'gtn-peregal' : 'gtn-peregal-' + params.AMBIENTE}"
  }

  triggers { pollSCM('H/5 * * * *') }   // revisa el repo cada 5 min y publica cada cambio en main

  stages {
    stage('Validar IaC') {
      steps {
        sh 'cfn-lint --version || pip3 install --quiet --user --break-system-packages cfn-lint'
        sh 'cfn-lint iac/*.yaml'
      }
    }

    stage('Construir sitio') {
      steps {
        sh 'python3 app/build.py'
      }
    }

    stage('Aprobación a producción') {
      when { expression { params.AMBIENTE == 'prod' } }
      steps {
        input message: '¿Publicar en PRODUCCIÓN?', ok: 'Publicar'   // HU-03: solo se publica al aprobarse
      }
    }

    stage('Desplegar infraestructura') {
      steps {
        withCredentials([file(credentialsId: 'aws-credentials', variable: 'AWS_SHARED_CREDENTIALS_FILE')]) {
          sh '''
            aws cloudformation deploy \
              --template-file iac/main.yaml \
              --stack-name "$STACK" \
              --capabilities CAPABILITY_NAMED_IAM \
              --no-fail-on-empty-changeset \
              --parameter-overrides NombreEquipo="$EQUIPO" Ambiente="$AMB" UsarCloudFront="$USAR_CF"
          '''
        }
      }
    }

    stage('Publicar en S3 e invalidar caché') {
      steps {
        withCredentials([file(credentialsId: 'aws-credentials', variable: 'AWS_SHARED_CREDENTIALS_FILE')]) {
          sh '''
            salida() { aws cloudformation describe-stacks --stack-name "$STACK" \
                         --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
            BUCKET=$(salida BucketSitio)
            DIST_ID=$(salida DistribucionId)
            URL=$(salida URLSitio)

            # HTML con caché corta para que los cambios se vean rápido; el resto con caché larga
            aws s3 sync app/dist "s3://$BUCKET" --delete --exclude "*.html" --cache-control "public,max-age=86400"
            aws s3 sync app/dist "s3://$BUCKET" --delete --exclude "*" --include "*.html" --cache-control "public,max-age=300"

            if [ -n "$DIST_ID" ] && [ "$DIST_ID" != "None" ]; then
              aws cloudfront create-invalidation --distribution-id "$DIST_ID" --paths "/*"
            fi
            echo "Sitio publicado en: $URL"
          '''
        }
      }
    }
  }

  post {
    success { echo "Despliegue OK en ${params.AMBIENTE}" }
    failure { echo 'Pipeline falló: revisar el log de la etapa en rojo' }
  }
}
