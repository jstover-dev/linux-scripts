#!/bin/bash

_exit(){ r=$1; shift; echo >&2 "$@"; exit "$r"; }

# Exit if not root
if [ ! "$(id -u)" -eq 0 ]; then _exit 1 "Must be root."; fi

# Read SSID / Password from stdin
read -r -p "SSID: " AP_SSID
read -r -s -p "Password: " AP_PASS
echo ''

install_packages(){
    apt remove -y --purge hostapd
    apt update
    apt updgrade -y
    apt install -y hostapd dnsmasq
}

configure_packages(){
    printf '%s\n' "Configuring packages..."

    if ! head -n1 /etc/dhcpcd.conf | grep -q 'denyinterfaces'; then
        sed -i '1i denyinterfaces wlan0' /etc/dhcpcd.conf
    fi

    # Set a static IP for wlan0
    cat > /etc/network/interfaces.d/access_point.conf <<EOF
allow-hotplug wlan0
iface wlan0 inet static
    address 10.1.2.1
    netmask 255.255.255.0
    network 10.1.2.0
    broadcast 10.1.2.255
EOF

    # Enable dnsmasq on wlan0 and set range
    cat > /etc/dnsmasq.conf <<EOF
interface=wlan0
dhcp-range=10.1.2.100,10.1.2.199,255.255.255.0,12h
EOF

    # Enable hostapd access point
    #cat > /etc/hostapd/hostapd.conf <<EOF
    cat > /etc/hostapd/hostapd.conf <<EOF
interface=wlan0
ssid=${AP_SSID}
wpa_passphrase=${AP_PASS}
country_code=AU
hw_mode=g
channel=6
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_key_mgmt=WPA-PSK
wpa_pairwise=CCMP
wpa_group_rekey=86400
ieee80211n=1
wmm_enabled=1
ht_capab=[HT40][SHORT-GI-20][DSSS_CCK-40]
EOF

}


install_packages
configure_packages
systemctl enable hostapd
systemctl enable dnsmasq

