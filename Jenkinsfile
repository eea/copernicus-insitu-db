def notifyBuild() {
  def details = """<h1>${env.JOB_NAME} - Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}</h1>
                   <p>Check console output at <a href="${env.BUILD_URL}/display/redirect">${env.JOB_BASE_NAME} - #${env.BUILD_NUMBER}</a></p>
                """
  emailext(
  subject: '$DEFAULT_SUBJECT',
  body: details,
  attachLog: true,
  compressLog: true,
  to: 'eea-edw-c-team-alerts@googlegroups.com',
  recipientProviders: [[$class: 'DevelopersRecipientProvider'], [$class: 'CulpritsRecipientProvider']]
  )
}

pipeline {
  agent {
    node { label 'docker-host' }
  }

  options {
    disableConcurrentBuilds()
    timeout(time: 60, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '20'))
  }

  environment {
    // per-build docker config, so the Docker Hub login is not written to the agent's shared ~/.docker
    DOCKER_CONFIG = "${WORKSPACE}/.docker"
    // BUILD_TAG has %2f for a / in the branch name, keep only what docker accepts in tags and names
    SAFE_BUILD_TAG = "${env.BUILD_TAG.toLowerCase().replaceAll('[^a-z0-9_.-]', '-')}"
    GIT_NAME = "copernicus-insitu-db"
    DOCKERHUB_REPO = "eeacms/copernicus-insitu-db"
    SONARQUBE_TAGS = "cis2.eea.europa.eu"
    // libraries copied into the static files: not our code, not analysed
    SONAR_THIRD_PARTY = "insitu/static/vendor/**,**/*.min.js,**/*.min.css,insitu/static/css/animate.css,insitu/static/js/formset/**,insitu/static/js/fnFilterOnReturn.js,insitu/static/js/jquery.base64.js,insitu/static/js/jquery_cookie.js,insitu/static/js/tableExport.js,insitu/static/js/vfs_fonts.js"
    // a release is a tag in this form: X.Y.Z, ex: 4.1.0
    TAG_PATTERN = '^[0-9]+[.][0-9]+[.][0-9]+$'
    // pinned, the scan results should not change because the scanner did
    TRIVY_IMAGE = "aquasec/trivy:0.76.0"
    // the image that is tested, scanned and (for a release tag) published
    APP_IMAGE = "insitu-app:${SAFE_BUILD_TAG}"
    // the same Dockerfile with the dev requirements, only used to run the test suite
    TEST_IMAGE = "insitu-tests:${SAFE_BUILD_TAG}"
  }

  // How a release happens:
  //  1. commit "Release X.Y.Z" on master (CHANGELOG.md) and push the tag X.Y.Z
  //  2. the tag is built, tested, smoke tested and scanned like any branch
  //  3. Release publishes X.Y.Z (and latest, if it is the newest release) to Docker Hub
  // Branches and pull requests run every stage except Release.
  stages {

    stage('Build images') {
      when {
        expression { !env.TAG_NAME || env.TAG_NAME ==~ env.TAG_PATTERN }
      }
      steps {
        withCredentials([usernamePassword(credentialsId: 'jekinsdockerhub', usernameVariable: 'DOCKERHUB_USERNAME', passwordVariable: 'DOCKERHUB_PASSWORD')]) { //betterleaks:allow
          script {
            try {
              // the Dockerfile pulls its base image from dhi.io (Docker Hardened Images)
              sh '''
                printf '%s' "$DOCKERHUB_PASSWORD" | docker login dhi.io -u "$DOCKERHUB_USERNAME" --password-stdin
                # --pull: always start from the current base image, so its fixes are picked up
                docker build --pull --no-cache --platform=linux/amd64 \
                  --label "org.opencontainers.image.revision=$GIT_COMMIT" \
                  --label "org.opencontainers.image.source=https://github.com/eea/$GIT_NAME" \
                  --label "org.opencontainers.image.version=${TAG_NAME:-$BRANCH_NAME}" \
                  -t "$APP_IMAGE" .
                docker build --platform=linux/amd64 --build-arg REQFILE=requirements-dev.txt -t "$TEST_IMAGE" .
              '''
            } finally {
              sh '''docker logout dhi.io || true'''
            }
          }
        }
      }
    }

    stage('Tests') {
      when {
        expression { !env.TAG_NAME || env.TAG_NAME ==~ env.TAG_PATTERN }
      }
      steps {
        // flake8, black and the Django tests, as the app runs: non-root, read-only root filesystem
        // (the tests use SQLite)
        sh '''TESTS_NAME="$SAFE_BUILD_TAG-tests" sh test/run-tests.sh "$TEST_IMAGE"'''
      }
    }

    // Start the image that was just built like production runs it (non-root, read-only root filesystem,
    // Postgres, migrations, gunicorn) and check that it serves, before anything is published.
    stage('Smoke test') {
      when {
        expression { !env.TAG_NAME || env.TAG_NAME ==~ env.TAG_PATTERN }
      }
      steps {
        sh '''SMOKE_NAME="$SAFE_BUILD_TAG-smoke" sh test/smoke.sh "$APP_IMAGE"'''
      }
    }

    // Trivy, on the image that was just built. Fixable HIGH and CRITICAL vulnerabilities fail the build, the ones
    // without a fix upstream are ignored. Findings can be accepted in a .trivyignore file in the root of the repository.
    // When the scan cannot run (ex: the vulnerability database cannot be downloaded) the build is marked unstable,
    // a Docker Hub or ghcr.io outage should not block a release.
    // The image is scanned from a tar file, so the Docker socket is not given to the scanner.
    stage('Scan image') {
      when {
        expression { !env.TAG_NAME || env.TAG_NAME ==~ env.TAG_PATTERN }
      }
      options {
        timeout(time: 15, unit: 'MINUTES')
      }
      steps {
        script {
          def rc = 1
          try {
            rc = sh(returnStatus: true, script: '''
              docker save -o image.tar "$APP_IMAGE"
              # no bind mount: the agent runs in a container, so its workspace path does not exist for the docker daemon
              # Trivy aborts when --ignorefile points to a missing file, so only pass it when there is one
              IGNORE=""
              if [ -f .trivyignore ]; then IGNORE="--ignorefile /tmp/.trivyignore"; fi
              scan() {
                cid=$(docker create -v trivy-cache:/root/.cache "$TRIVY_IMAGE" image --quiet --input /tmp/image.tar --scanners vuln $IGNORE "$@" --table-mode detailed)
                docker cp image.tar "$cid:/tmp/image.tar"
                if [ -f .trivyignore ]; then docker cp .trivyignore "$cid:/tmp/.trivyignore"; fi
                rc=0
                docker start -a "$cid" || rc=$?
                docker rm -v "$cid" > /dev/null
                return $rc
              }
              scan --severity HIGH,CRITICAL --ignore-unfixed --exit-code 10
            ''')
          } finally {
            sh(returnStatus: true, script: '''rm -f image.tar''')
          }
          if (rc == 10) {
            error "Trivy found fixable HIGH or CRITICAL vulnerabilities in the image, see the list above"
          } else if (rc != 0) {
            unstable "Trivy could not scan the image (exit code ${rc})"
          }
        }
      }
    }

    // Static analysis, with the coverage and the test results of the Tests stage. It does not block a release.
    stage('Report to SonarQube') {
      when {
        expression { !env.TAG_NAME }
      }
      steps {
        catchError(buildResult: 'SUCCESS', stageResult: 'UNSTABLE') {
          script {
            def scannerHome = tool 'SonarQubeScanner';
            def nodeJS = tool 'NodeJS11';
            withSonarQubeEnv('Sonarqube') {
              // test-reports/ is written by test/run-tests.sh in the Tests stage
              sh """export PATH=$PATH:${scannerHome}/bin:${nodeJS}/bin; sonar-scanner \
                -Dsonar.projectKey="${GIT_NAME}" -Dsonar.projectName="${GIT_NAME}" -Dsonar.branch.name="${BRANCH_NAME}" \
                -Dsonar.sources=insitu,picklists,copernicus \
                -Dsonar.exclusions=**/tests/**,**/setup.py,${SONAR_THIRD_PARTY} \
                -Dsonar.python.coverage.reportPaths=test-reports/coverage.xml \
                -Dsonar.coverage.exclusions=**/migrations/**,**/static/**,**/templates/** \
                -Dsonar.python.xunit.reportPath=test-reports/tests/junit.xml \
                -Dsonar.python.xunit.skipDetails=true"""
              sh '''try=2; while [ \$try -gt 0 ]; do curl -s -XPOST -u "${SONAR_AUTH_TOKEN}:" "${SONAR_HOST_URL}api/project_tags/set?project=${GIT_NAME}-${BRANCH_NAME}&tags=${SONARQUBE_TAGS},${BRANCH_NAME}" > set_tags_result; if [ \$(grep -ic error set_tags_result ) -eq 0 ]; then try=0; else cat set_tags_result; echo "... Will retry"; sleep 60; try=\$(( \$try - 1 )); fi; done'''
            }
          }
        }
      }
    }

    // Publish the image that was just built and tested from the tag. latest only moves to the newest release,
    // so rebuilding an old tag does not take it backwards.
    stage('Release') {
      when {
        expression { (env.TAG_NAME ?: '') ==~ env.TAG_PATTERN }
      }
      steps {
        withCredentials([usernamePassword(credentialsId: 'jekinsdockerhub', usernameVariable: 'DOCKERHUB_USER', passwordVariable: 'DOCKERHUB_PASS')]) { //betterleaks:allow
          script {
            try {
              sh '''
                set -e
                VERSION="$TAG_NAME"
                git fetch -q --force "https://github.com/eea/$GIT_NAME.git" "refs/tags/*:refs/tags/*"
                # a tag only releases what is on master, anybody with write access can push a tag
                if [ "$(git rev-parse --is-shallow-repository)" = "true" ]; then git fetch -q --unshallow "https://github.com/eea/$GIT_NAME.git" master; else git fetch -q "https://github.com/eea/$GIT_NAME.git" master; fi
                if ! git merge-base --is-ancestor HEAD FETCH_HEAD; then
                  echo "The commit tagged $VERSION is not on master, not releasing it"
                  exit 1
                fi
                echo "Releasing $DOCKERHUB_REPO:$VERSION"
                printf '%s' "$DOCKERHUB_PASS" | docker login -u "$DOCKERHUB_USER" --password-stdin
                docker tag "$APP_IMAGE" "$DOCKERHUB_REPO:$VERSION"
                docker push "$DOCKERHUB_REPO:$VERSION"
                NEWEST=$(git tag | grep -E "$TAG_PATTERN" | sort -V | tail -n 1)
                if [ "$NEWEST" = "$VERSION" ]; then
                  docker tag "$APP_IMAGE" "$DOCKERHUB_REPO:latest"
                  docker push "$DOCKERHUB_REPO:latest"
                else
                  echo "$VERSION is not the newest release ($NEWEST), latest is left alone"
                fi
              '''
            } finally {
              sh '''docker logout || true'''
            }
          }
        }
      }
    }

  }

  post {
    always {
      // the images built here are not needed once the build is over
      sh '''
        docker rmi "$APP_IMAGE" "$TEST_IMAGE" > /dev/null 2>&1 || true
        if [ -n "${TAG_NAME:-}" ]; then
          docker rmi "$DOCKERHUB_REPO:$TAG_NAME" > /dev/null 2>&1 || true
          docker rmi "$DOCKERHUB_REPO:latest" > /dev/null 2>&1 || true
        fi
      '''
      cleanWs(cleanWhenAborted: true, cleanWhenFailure: true, cleanWhenNotBuilt: true, cleanWhenSuccess: true, cleanWhenUnstable: true, deleteDirs: true)
    }
    // a new tag is a new job without a previous build, so report every failure instead of only the changes
    failure {
      script { notifyBuild() }
    }
    unstable {
      script { notifyBuild() }
    }
    fixed {
      script { notifyBuild() }
    }
  }
}
