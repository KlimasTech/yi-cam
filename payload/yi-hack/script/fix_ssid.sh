#!/bin/sh
# fix_ssid.sh - naprawia SSID w partycji "conf" (/dev/mtdblock7), ktora czyta oryginalna
# (zamknieta) aplikacja Yi. Na czesci kamer proces `dispatch` psuje PIERWSZY bajt SSID
# przy kazdym starcie; kamera laczy sie wtedy z Wi-Fi przez yi-hack, ale aplikacja Yi
# pokazuje ekran parowania. Skrypt jest WYLACZONY dopoki w etc/system.conf nie ma FIX_SSID.
#
# Wlaczenie:  w yi-hack/etc/system.conf ustaw  FIX_SSID=NazwaTwojejSieci  (do 63 znakow,
#             bez znaku '=' na poczatku). Wpis crona jest w domyslnym CRONTAB paczki.
# Bezpieczenstwo: pisze TYLKO gdy wszystkie bajty SSID poza pierwszym sie zgadzaja, a
#             pierwszy jest bledny - wtedy zapisuje 1 bajt (nie czysci pola, nie zuzywa flasha).
#             Inna zawartosc pola (inny uklad partycji) = brak zapisu i wpis w logu.
# Test na pliku zamiast flasha:  FIX_SSID_MTD=/tmp/test.bin sh fix_ssid.sh

export PATH=/usr/bin:/usr/sbin:/bin:/sbin:/home/base/tools:/home/app/localbin:/home/base:/tmp/sd/yi-hack/bin:/tmp/sd/yi-hack/sbin:/tmp/sd/yi-hack/usr/bin:/tmp/sd/yi-hack/usr/sbin

YI_HACK_PREFIX="/tmp/sd/yi-hack"
CONF="$YI_HACK_PREFIX/etc/system.conf"
LOG="/tmp/sd/fix_ssid.log"
MTD="${FIX_SSID_MTD:-/dev/mtdblock7}"
OFFSET="${FIX_SSID_OFFSET:-28}"

SSID="${FIX_SSID_VALUE:-$(grep '^FIX_SSID=' "$CONF" 2>/dev/null | cut -d= -f2-)}"
[ -z "$SSID" ] && exit 0
# log nie rosnie bez konca (cron co 5 min): wpisy tylko dopoki plik < 64 kB
log() {
    size=0
    [ -f "$LOG" ] && size=$(ls -l "$LOG" | tr -s ' ' | cut -d' ' -f5)
    [ "${size:-0}" -lt 65536 ] && echo "$(date) $*" >> "$LOG"
    return 0
}
[ ${#SSID} -gt 63 ] && { log "FIX_SSID dluzszy niz 63 znaki - pomijam"; exit 0; }
[ -r "$MTD" ] || exit 0

# Odczyt wylacznie przez hexdump (dd bs=1 skip=N na tej kamerze potrafi dac przesuniety wynik).
want=$(printf '%s' "$SSID" | hexdump -v -e '/1 "%02x"')
len=${#SSID}
cur=$(hexdump -v -s "$OFFSET" -n "$len" -e '/1 "%02x"' "$MTD" 2>/dev/null)

[ "$cur" = "$want" ] && exit 0                    # SSID poprawny

if [ "${cur#??}" != "${want#??}" ]; then
    log "pole SSID ma inna zawartosc niz oczekiwana (nie tylko 1. bajt) - nie zapisuje"
    exit 0
fi

first=${want%"${want#??}"}                        # pierwsze 2 znaki hex = 1. bajt SSID
oct=$(printf '%03o' "0x$first")
log "pierwszy bajt SSID bledny (0x${cur%"${cur#??}"}), ustawiam 0x$first"
printf "\\$oct" | dd of="$MTD" bs=1 seek="$OFFSET" count=1 conv=notrunc 2>/dev/null
sync
