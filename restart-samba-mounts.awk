#!/usr/bin/env -S awk -f

BEGIN {
    cmd = "date '+%s.%N'"
    cmd | getline timestamp
    close(cmd)
    f = "/tmp/sc-unit-files." timestamp;
    system("sudo systemctl list-unit-files > " f);
    ARGV[ARGC++] = f
}

/^mnt-samba-.*\.mount/{
    system("sudo systemctl restart "$1);
    print "[OK] " $1;
}        

END {
    system("rm " f);
}
