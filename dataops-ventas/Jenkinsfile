// Pipeline DataOps - La Curacao (Grupo EFE): consolidacion automatica de ventas diarias de smartphones
// Datos simulados con fines academicos.
// Ejecuta en Jenkins sobre Windows (por eso se usa "bat" y no "sh").
pipeline {
    agent any

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timeout(time: 15, unit: 'MINUTES')
    }

    // Ejecucion automatica: lunes a sabado a las 7 a.m. (antes de abrir las tiendas)
    triggers {
        cron('H 7 * * 1-6')
    }

    parameters {
        string(name: 'DIAS', defaultValue: '30', description: 'Dias de ventas a procesar')
        choice(name: 'ESCENARIO', choices: ['NORMAL', 'DATOS_CON_ERRORES'],
               description: 'NORMAL = 3% de errores. DATOS_CON_ERRORES = 25% (la puerta de calidad debe detener el pipeline)')
        booleanParam(name: 'ENVIAR_CORREO', defaultValue: false, description: 'Enviar notificacion por correo al terminar')
        string(name: 'CORREO', defaultValue: 'tu_correo@gmail.com', description: 'Destinatario de la notificacion')
    }

    environment {
        PYTHONIOENCODING = 'utf-8'
        TASA_ERROR = "${params.ESCENARIO == 'DATOS_CON_ERRORES' ? '0.25' : '0.03'}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                bat 'git log -1 --oneline'
            }
        }

        stage('Verificar entorno') {
            steps {
                bat 'python --version'
            }
        }

        stage('Recibir datos de tiendas') {
            steps {
                bat "python scripts\\generar_datos.py --dias ${params.DIAS} --tasa-error ${env.TASA_ERROR}"
            }
        }

        stage('Extraer') {
            steps {
                bat 'python etl\\extraer.py'
            }
        }

        stage('Transformar') {
            steps {
                bat 'python etl\\transformar.py'
            }
        }

        stage('Pruebas unitarias') {
            steps {
                bat 'python -m unittest discover -s tests -v'
            }
        }

        stage('Validar calidad') {
            steps {
                bat 'python etl\\validar.py'
            }
        }

        stage('Cargar y reportar') {
            steps {
                bat 'python etl\\cargar.py'
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'output/**', allowEmptyArchive: true, fingerprint: true
        }
        success {
            echo 'Pipeline completado: reporte de ventas publicado.'
            script {
                if (params.ENVIAR_CORREO) {
                    mail to: params.CORREO,
                         subject: "[OK] La Curacao - Reporte de ventas - ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                         body: "El pipeline termino correctamente.\nReporte: ${env.BUILD_URL}artifact/output/reporte_ventas.html\nDetalle: ${env.BUILD_URL}console"
                }
            }
        }
        failure {
            echo 'Pipeline FALLIDO: revisar la etapa en rojo y el archivo registros_rechazados.csv'
            script {
                if (params.ENVIAR_CORREO) {
                    mail to: params.CORREO,
                         subject: "[FALLO] La Curacao - Pipeline de ventas - ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                         body: "El pipeline fallo. Los datos NO fueron cargados.\nRevisar: ${env.BUILD_URL}console\nRechazados: ${env.BUILD_URL}artifact/output/registros_rechazados.csv"
                }
            }
        }
    }
}
