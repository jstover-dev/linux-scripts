#! /bin/bash
# NAT for WiFi / ethernet internet sharing

ETHDEV=eth0
WLANDEV=wlan0
NETMASK=255.255.255.0
ETHDEV_IP=10.0.4.1

DHCP_SERVER=dnsmasq

echo    
echo Configuring laptop as a ${WLANDEV} to ${ETHDEV} NAT router:
echo WAN = ${WLANDEV}, DHCP 
echo LAN = ${ETHDEV}, ${ETHDEV_IP}, ${NETMASK} 
echo 
echo Note:
echo "[?] Assuming a DHCP service is provided on ${ETHDEV} by ${DHCP_SERVER}"

# flush iptables
echo "[*] Flushing ip tables..."
iptables -F

# disable current dhcp server
echo "[*] Restarting DHCP daemon..."
/etc/init.d/${DHCP_SERVER} restart

# Accept all traffic
iptables -P INPUT ACCEPT
iptables -P OUTPUT ACCEPT
iptables -P FORWARD ACCEPT

# General new connection rate limiting for DOS and Brute Force protection
iptables -I INPUT -p TCP -m state --state NEW -m limit --limit 30/minute --limit-burst 5 -j ACCEPT

# Configure a port for the LAN hooked to ${ETHDEV}
ifconfig ${ETHDEV} ${ETHDEV_IP} netmask ${NETMASK} up

# Enable IP forwarding
echo "[*] Enabling IPv4 Forwarding..."
sysctl net.ipv4.ip_forward=1

# Create a NAT firewall
# WAN = ${WLANDEV}, LAN = ${ETHDEV}
echo "[*] Creating a NAT firewall..."
iptables -t nat -A POSTROUTING -o ${WLANDEV} -j MASQUERADE
iptables -A FORWARD -i ${WLANDEV} -o ${ETHDEV} -m state --state RELATED,ESTABLISHED -j ACCEPT
iptables -A FORWARD -i ${ETHDEV} -o ${WLANDEV} -j ACCEPT

# Another step is to tell the routing table on which interface to listen 
# to for the 255.255.255.255 broadcasts (dhcp):
echo "[*] Updating routing table to listen on ${ETHDEV} for "
echo "    broadcasts to 255.255.255.255"
ip route add 255.255.255.255 dev ${ETHDEV}

echo
echo Now the LAN machine should be able to connect to the wild wild world via the laptop.
echo
