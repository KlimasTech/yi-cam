#!/bin/sh

export PATH=/usr/bin:/usr/sbin:/bin:/sbin:/home/base/tools:/home/app/localbin:/home/base:/tmp/sd/yi-hack/bin:/tmp/sd/yi-hack/sbin:/tmp/sd/yi-hack/usr/bin:/tmp/sd/yi-hack/usr/sbin
export LD_LIBRARY_PATH=/lib:/usr/lib:/home/lib:/home/qigan/lib:/home/app/locallib:/tmp/sd:/tmp/sd/gdb:/tmp/sd/yi-hack/lib

YI_HACK_PREFIX="/tmp/sd/yi-hack"

. $YI_HACK_PREFIX/www/cgi-bin/validate.sh

if ! $(validateQueryString $QUERY_STRING); then
    printf "Content-type: application/json\r\n\r\n"
    printf "{\n"
    printf "\"%s\":\"%s\"\\n" "error" "true"
    printf "}"
    exit
fi

VOL="1"
VOLDB="0"
IS_DB="0"

# Parametry: lang (ignorowany - jedyny głos to polski), vol albo voldb
for I in 1 2
do
    PARAM="$(echo $QUERY_STRING | cut -d'&' -f$I | cut -d'=' -f1)"
    VALUE="$(echo $QUERY_STRING | cut -d'&' -f$I | cut -d'=' -f2)"

    if [ "$PARAM" == "vol" ] ; then
        VOL="$VALUE"
        IS_DB="0"
    elif [ "$PARAM" == "voldb" ] ; then
        VOLDB="$VALUE"
        IS_DB="1"
    fi
done

if ! $(validateNumber $VOL); then
    printf "{\n"
    printf "\"%s\":\"%s\",\\n" "error" "true"
    printf "\"%s\":\"%s\"\\n" "description" "Invalid volume"
    printf "}"
    exit
fi
if ! $(validateNumber $VOLDB); then
    printf "{\n"
    printf "\"%s\":\"%s\",\\n" "error" "true"
    printf "\"%s\":\"%s\"\\n" "description" "Invalid volume (dB)"
    printf "}"
    exit
fi

read -r POST_DATA

printf "Content-type: application/json\r\n\r\n"

TTS_BIN="$YI_HACK_PREFIX/bin/espeak-ng"
TTS_RS="$YI_HACK_PREFIX/bin/tts_resample"
TTS_DATA="$YI_HACK_PREFIX/usr/share"

if [ -f "$TTS_BIN" ] && [ -f "$TTS_RS" ] && [ -e /tmp/audio_in_fifo ]; then
    TMP_FILE="/tmp/sd/speak.pcm"
    if [ ! -f $TMP_FILE ]; then
        # espeak-ng (głos polski) -> WAV 22 kHz -> PCM 16 kHz mono
        echo "$POST_DATA" | "$TTS_BIN" --path="$TTS_DATA" -v pl -s 150 --stdout | "$TTS_RS" > $TMP_FILE
        if [ ! -s $TMP_FILE ]; then
            rm -f $TMP_FILE
            printf "{\n"
            printf "\"%s\":\"%s\",\\n" "error" "true"
            printf "\"%s\":\"%s\"\\n" "description" "TTS synthesis failed"
            printf "}"
            exit
        fi
        speaker on > /dev/null
        if [ "$IS_DB" == "1" ]; then
            cat $TMP_FILE | pcmvol -G $VOLDB > /tmp/audio_in_fifo
        else
            cat $TMP_FILE | pcmvol -g $VOL > /tmp/audio_in_fifo
        fi
        sleep 1
        speaker off > /dev/null
        rm $TMP_FILE

        printf "{\n"
        printf "\"%s\":\"%s\",\\n" "error" "false"
        printf "\"%s\":\"%s\"\\n" "description" "$POST_DATA"
        printf "}"
    else
        printf "{\n"
        printf "\"%s\":\"%s\",\\n" "error" "true"
        printf "\"%s\":\"%s\"\\n" "description" "Speaker busy"
        printf "}"
    fi
else
    if [ ! -f "$TTS_BIN" ] || [ ! -f "$TTS_RS" ]; then
        printf "{\n"
        printf "\"%s\":\"%s\",\\n" "error" "true"
        printf "\"%s\":\"%s\"\\n" "description" "TTS engine not found"
        printf "}"
    elif [ ! -e /tmp/audio_in_fifo ]; then
        printf "{\n"
        printf "\"%s\":\"%s\",\\n" "error" "true"
        printf "\"%s\":\"%s\"\\n" "description" "Audio input disabled"
        printf "}"
    fi
fi
