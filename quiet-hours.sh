#!/bin/bash
#
# exit with status 0 for "quiet hours"
# exit with status 1 for any other time
#
# Change the delimiters of each case condition to set a schedule based on the
# current HOUR.
#
# ;& causes fallthrough to the next condition
# ;; ends the fallthrough
#
# This syntax requires Bash v4.0+

# %H     hour (00..23)
HOUR=$(date '+%H')

# %u     day of week (1..7); 1 is Monday
DOW=$(date '+%u')

# Weekend Schedule
if [ $DOW -eq 6 ] || [ $DOW -eq 7 ]; then
	case $HOUR in
		00) ;&
		01) ;&
		02) ;&
		03) ;&
		04) ;&
		05) ;&
		06) ;&
		07) ;&
		08) exit 1 ;;

		09) ;&	# Quiet 9am - midnight
		10) ;&
		11) ;&
		12) ;&
		13) ;&
		14) ;&
		15) ;&
		16) ;&
		17) ;&
		18) ;&
		19) ;&
		20) ;&
		21) ;&
		22) ;&
		23) exit 0 ;;
	esac

# Weekday Schedule
else
	case $HOUR in
		01) ;&
		02) ;&
		03) ;&
		04) ;&
		05) ;&
		06) ;&
		07) exit 1 ;;

		08) ;& # Quiet 8am midday
		09) ;&
		10) ;&
		11) ;&
		12)  exit 0 ;;

		13) ;&
		14) ;&
		15) ;&
		16) ;&
		17) exit 1 ;;

		18) ;& # Quiet 6pm - midnight
		19) ;&
		20) ;&
		21) ;&
		22) ;&
		23) ;&
		24) exit 0 ;;
	esac
fi

