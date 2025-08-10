#!/bin/sh
JENKINS_URL=
JENKINS_USER=
JENKINS_PASS=
JOB_NAME=
JOB_TOKEN=
CURL="curl -L -v --user $JENKINS_USER:$JENKINS_PASS"

exit
crumb=$(${CURL} "${JENKINS_URL}"'/crumbIssuer/api/xml?xpath=concat(//crumbRequestField,":",//crumb)')
${CURL} -H "${crumb}" "${JENKINS_URL}/job/${JOB_NAME}/build?token=${JOB_TOKEN}&cause=build.sr.ht"

