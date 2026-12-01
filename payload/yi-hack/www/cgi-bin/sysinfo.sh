#!/bin/sh
# Lekki odczyt RAM / swap / karty SD / uptime / load dla panelu.
printf "Content-type: application/json\r\n\r\n"
awk '/^MemTotal/{t=$2}/^MemAvailable/{a=$2}/^MemFree/{f=$2}/^Buffers/{b=$2}/^Cached/{c=$2}/^SwapTotal/{st=$2}/^SwapFree/{sf=$2}
END{if(a=="")a=f+b+c; printf "{\"mem_total\":%d,\"mem_avail\":%d,\"mem_cached\":%d,\"swap_total\":%d,\"swap_free\":%d,",t,a,c,st,sf}' /proc/meminfo
SD=$(df -k /tmp/sd 2>/dev/null | awk 'NR>1{for(i=1;i<=NF;i++)if($i~/%$/){t=$(i-3);u=$(i-2);f=$(i-1)}}END{if(t!="")printf "\"sd_total\":%d,\"sd_used\":%d,\"sd_free\":%d,",t,u,f}')
[ -z "$SD" ] && SD='"sd_total":0,"sd_used":0,"sd_free":0,'
printf '%s' "$SD"
read UP IDLE < /proc/uptime
read L1 L2 L3 REST < /proc/loadavg
printf '"uptime":"%s","load":"%s %s %s"}' "$UP" "$L1" "$L2" "$L3"
