#!/bin/sh

EDGE_KEY=${EDGE_KEY}
EDGE_ID=${EDGE_ID}

CONTAINER_NAME=portainer_edge_agent

usage(){ echo "Usage: $0 [start|stop|restart|logs]"; }

portainer_start(){
    sudo docker run -d \
    -v /var/run/docker.sock:/var/run/docker.sock \
    -v /var/lib/docker/volumes:/var/lib/docker/volumes \
    -v /:/host \
    -v portainer_agent_data:/data \
    --restart always \
    -e EDGE=1 \
    -e EDGE_ID=${EDGE_ID} \
    -e EDGE_KEY=${EDGE_KEY} \
    -e EDGE_INSECURE_POLL=1 \
    --name ${CONTAINER_NAME} \
    portainer/agent:2.11.1
}

portainer_stop(){
    sudo docker stop ${CONTAINER_NAME}
    sudo docker container rm ${CONTAINER_NAME}
}

portainer_logs(){
    sudo docker logs ${CONTAINER_NAME}
}

portainer_restart(){
    portainer_stop
    portainer_start
}


case $1 in
    start) portainer_start ;;
    stop) portainer_stop ;;
    restart) portainer_restart ;;
    logs) portainer_start ;;
    *) usage; exit 1;;
esac

