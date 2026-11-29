#!/bin/sh
# go2rtc dla podgladu w przegladarce (uruchamiany z system.sh gdy GO2RTC_WEB=yes).
#
# - API/strumienie na :1984, bez logowania (siec lokalna!), CORS "*"
#     http://ADRES:1984/api/stream.mp4?src=cam      640x360 (lekki)
#     http://ADRES:1984/api/stream.mp4?src=cam_hd   wysoka rozdzielczosc
# - zrodlem jest h264grabber (jak w natywnym trybie go2rtc), nie serwer RTSP kamery
# - wlasny RTSP i WebRTC go2rtc wylaczone: RTSP :554 zostaje przy RTSP_ALT z system.conf
# - petla pilnuje restartu (go2rtc 1.9.14 na arm potrafi paść przy rozlaczeniu klienta)
# Kamera ma ok. 60 MB RAM: go2rtc zajmuje 6-10 MB, wlaczaj tylko gdy potrzebujesz podgladu.
YI=/tmp/sd/yi-hack
MODEL=$(cat $YI/model_suffix)
cat > /tmp/go2rtc_web.yaml <<EOF
api:
  listen: ":1984"
  origin: "*"
rtsp:
  listen: ""
webrtc:
  listen: ""
streams:
  cam:
    - exec:$YI/bin/h264grabber -m $MODEL -r low#backchannel=0
  cam_hd:
    - exec:$YI/bin/h264grabber -m $MODEL -r high#backchannel=0
log:
  level: warn
EOF
while true; do
  $YI/bin/go2rtc -config /tmp/go2rtc_web.yaml > /dev/null 2>&1
  sleep 2
done
