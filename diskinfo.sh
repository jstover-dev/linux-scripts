#!/bin/bash
#
# diskinfo.sh
#
# Joshua Stover, 2017

# What an unreadable piece of shit -JS 2018

DISK_MOUNT_PREFIX=/media/disk

# colours
txtred="$(tput setaf 1 2>/dev/null || echo '\e[0;31m')"  # Red
txtgrn="$(tput setaf 2 2>/dev/null || echo '\e[0;32m')"  # Green
txtylw="$(tput setaf 3 2>/dev/null || echo '\e[0;33m')"  # Yellow
txtblu="$(tput setaf 4 2>/dev/null || echo '\e[0;34m')"
txtcyn="$(tput setaf 6 2>/dev/null || echo '\e[0;36m')"  # Cyan
txtrst="$(tput sgr 0 2>/dev/null || echo '\e[0m')"  # Text Reset

# Size in TB
TB=$(df --total -H ${DISK_MOUNT_PREFIX}/* | tail -n1)
TB_SIZE=$(echo ${TB} | awk '{print $2}')
TB_FREE=$(echo ${TB} | awk '{print $4}')

# Size in bytes
BYTES=$(df --total -B1 ${DISK_MOUNT_PREFIX}/* | tail -n1)
BYTES_SIZE=$(echo ${BYTES} | awk '{print $2}')
BYTES_FREE=$(echo ${BYTES} | awk '{print $4}')

# Percentage free from bytes
PERCENT_FREE=$(echo "scale=4; ( ${BYTES_FREE} / ${BYTES_SIZE} ) * 100"  | bc)

df_size(){ echo $@ | awk '{print $2}'; }
df_free(){ echo $@ | awk '{print $3}'; }
df_used(){ echo $@ | awk '{print $4}'; }
df_perc(){ echo $@ | awk '{print $5}' | sed 's/\%$//'; }

# return 0 (true) if $1 > $2 else return 1 (false)
greater(){
	if echo $1 $2 | awk '{exit !($1>$2)}'; then return 0; else return 1; fi
}

print_seperator(){ printf "%0.s-" `seq 79`; printf "\n"; }


percentage(){
	local percent=$1
	local total=$2
	echo "$(echo scale=3\; ${total} / 100 \* ${percent} | bc) / 1" | bc
}

print_graph(){
	local name=$1; shift
	local mnt=$1; shift; DF=$@
	local width=50
	local percent_yellow=60
	local percent_red=90
	local completed=$(percentage ${width} $(df_perc ${DF}))
	local remaining=$(( ${width} - ${completed} ))

	printf "%9s %4s [" ${name} $(df_size ${DF})

	if [ ${completed} -gt 0 ]; then
		local n_yellow=$(percentage ${percent_yellow} ${width})
		local n_red=$(percentage ${percent_red} ${width})
		printf ${txtgrn}
		if [ ${completed} -gt ${n_yellow} ]; then
			printf "%0.s=" `seq ${n_yellow}`
			printf ${txtylw}
			if [ ${completed} -gt ${n_red} ]; then
				printf "%0.s=" `seq $((${n_red} - ${n_yellow}))`
				printf ${txtred}
				printf "%0.s=" `seq $((${completed} - ${n_red}))`
			else
				printf "%0.s=" `seq $((${completed} - ${n_yellow}))`
			fi
		else
			printf "%0.s=" `seq ${completed}`
		fi
		printf "${txtrst}"
	fi
	if [ ${remaining} -gt 0 ]; then
		printf "%0.s." `seq $remaining`
	fi
	printf "] %s%% %6s\t%s" $(df_perc ${DF}) $(df_used ${DF}) ${mnt}
	printf "\n"
}

_findmounts(){
	mount | grep '/media/disk' | grep -v 'autofs\|overlay'
}
export -f _findmounts

print_diskfree_graphs(){
	_findmounts | sort -k3 | while read -r mnt_info; do
		dev=$(echo ${mnt_info} | awk '{print $1}')
		mnt=$(echo ${mnt_info} | awk '{print $3}')
		print_graph ${dev} ${mnt} $(df -H ${dev} | tail -n1)

		printf ${txtcyn}
		ls --color=none -I'lost+found' "${mnt}" | xargs echo

		printf "${txtrst}\n"
	done
	printf "\n"
	df_total=$(_findmounts | awk '{print $1}' | xargs df --total -H | tail -n1)
	print_graph Total "" ${df_total}
}

printf "\n"
print_diskfree_graphs

unset _findmounts
