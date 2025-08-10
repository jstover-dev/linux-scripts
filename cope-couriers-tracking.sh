#!/bin/sh

URL='https://www.cope.com.au/wp-admin/admin-ajax.php'
CONSIGNMENT_ID=$1

usage(){
    echo "Print the latest consignment tracking information from COPE couriers"
    echo "Usage: $0 [CONSIGNMENT_ID]"
}

if [ $# -ne 1 ]; then usage; exit 1; fi


curl "$URL" --silent --data-raw 'action=get_consignment&consignment_code='"$CONSIGNMENT_ID" | w3m -T text/html -dump

