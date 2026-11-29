# Inwentarz karty SD kamery wzorcowej (stan z 28.11.2026)

Karta: microSD 16 GB, FAT32, 1,5 GB zajęte. Poniżej każdy element korzenia karty i decyzja, czy trafił do paczki.

| Element | Rozmiar | Co to jest | W paczce? |
|---|---|---|---|
| `yi-hack/` | 15 MB (408 plików bez `www/record`) | firmware yi-hack 0.3.7 y291ga + panel + TTS | **tak** (bez sekretów) |
| `yi-hack/www/record` | 1,3 GB | punkt montowania bind do `/tmp/sd/record` (nagrania), nie plik | nie |
| `lower_half_init.sh` | 6,5 kB | start systemu; wersja z karty ma 2 lokalne zmiany | zastąpiony oficjalnym |
| `lower_half_init.sh.bak-przed-gpio-fix`, `.y211ga-bak` | po 6,5 kB | kopie robocze | nie |
| `Factory/` | 40 kB | instalator (`config.sh`, `configure_wifi.sh`, `factory_test.sh`, `configure_wifi.cfg`) | tak, **bez** `configure_wifi.cfg` (zawiera Wi-Fi) i z oficjalnymi plikami |
| `.fw_upgrade.conf/` | 8 kB | kopia domyślnej konfiguracji z aktualizacji firmware | nie (zawiera stare konfiguracje MQTT/proxychains, hostname) |
| `backup/` | 130 MB | zrzuty partycji flash (`mtdblock0-7.bin`), `mtd.txt`, `homever.txt`, `yi-hack-sd-backup.tar.gz` | nie — unikalne dla kamery (Wi-Fi w `mtdblock7`) |
| `mtdblock7_*.bin` (5 plików po 64 kB) | 320 kB | kopie partycji `conf` (zawierają SSID i hasło Wi-Fi) | **nie** |
| `block0_before.bin`, `block0_fixed.bin` | 8 kB | zrzuty bloku 0 z naprawy | nie |
| `flash_erase` | 26 kB | narzędzie do kasowania flash (unbrick) | nie |
| `restore.tar.gz` | 16 MB | stara kopia karty | nie |
| `yi-hack.y211ga-bak/` | 16 MB | stare drzewo y211ga (po zamianie modelu) | nie |
| `mqtt_bak/`, `panel_bak/`, `ptz_bak/` | 0,2–2 MB | kopie zapasowe z sesji zmian | nie |
| `record/` | 1,3 GB | nagrania (katalogi godzinowe `RRRR Y MM M DD D HH H`) | nie, w paczce tylko pusty `record/` |
| `swapfile` | 64 MB | plik swap (kamera tworzy sama, `SWAP_FILE=yes`) | nie |
| `dispatch.log`, `log/`, `hack_wififailsafe.log`, `fix_ssid.log`, `extract.log`, `hack_result.txt` | ~190 kB | logi | nie |
| `FOUND.000/`, `System Volume Information/` | 40 kB | artefakty Windows (chkdsk, indeks) | nie |

## Zawartość `yi-hack/` (wzorzec → paczka)

| Katalog | Rozmiar | Uwagi |
|---|---|---|
| `bin/` | 9,5 MB | busybox, dropbear, go2rtc (4,6 MB), imggrabber, rtsp_server_yi, rRTSPServer, python3, `espeak-ng`, `tts_resample`, `cloudAPI*` |
| `lib/` | 4,2 MB | biblioteki (libwolfssl, libffi, libjq, libonig, `ipc_multiplex.so`, ...) |
| `usr/` | 2 MB | aplety busybox (`bin`, `sbin`), `usr/libexec` (112 kB), `usr/share/espeak-ng-data` (polski głos, 0,8 MB) |
| `www/` | 0,4 MB bez nagrań | `index.html.gz` (panel), `cgi-bin/` (26 plików), `onvif/` |
| `script/` | 76 kB | `system.sh`, `wd.sh`, `service.sh`, `check_conf.sh`, `time_lapse.sh`, `ftppush.sh`, `thumb.sh`, ... |
| `sbin/` | 130 kB | `mdnsd`, `pure-ftpd`, `dropbear`, `mkswap` |
| `etc/` | 0,1 MB | `system.conf`, `camera.conf`, `defaults.tar.bz2`, znaki wodne `wm_res/`, `watermark/blank.bmp`, `fallback.jpg`, szablony WSD i ONVIF |
| `.micropython/` | 3 kB | `mip` dla micropythona (oficjalne) |
| `model_suffix`, `version` | 13 B | `y291ga`, `0.3.7` |

## Elementy dotyczące konkretnego egzemplarza (nie ma ich w paczce)

`etc/system.conf` (hasła `PASSWORD`, `SSH_PASSWORD`, `FTP_PASSWORD`), `etc/hostname`, `etc/dropbear/*_host_key` (klucze hosta SSH),
`Factory/configure_wifi.cfg` (SSID i hasło Wi-Fi), partycja `conf` w `backup/mtdblock7.bin`, `script/fix_ssid.sh` (stały SSID).
