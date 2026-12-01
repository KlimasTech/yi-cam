# Zmiany względem oficjalnego yi-hack-Allwinner-v2 0.3.7 (y291ga)

Porównanie: oficjalne `y291ga_0.3.7.tgz` (382 pliki) kontra paczka yi-cam (408 plików). Wyniki z SHA-256 plik po pliku.

## Aktualizacja: go2rtc 1.10.0, y211ga, przełączniki podglądu

- `bin/go2rtc` 1.9.14 → **1.10.0** (`go2rtc_linux_armv6`, 5,0 MB; sprawdzone na y21ga: `go2rtc -version`).
- Nowa paczka **y211ga** (`base/y211ga/` z oficjalnego `y211ga_0.3.7.tgz`; od y21ga różni się tylko `lower_half_init.sh`,
  `model_suffix` i `defaults.tar.bz2`, reszta `Factory/` identyczna).
- Panel, Usługi → **Podgląd w przeglądarce (go2rtc)**: przełączniki `GO2RTC_WEB` i `SNAPSHOT_NOAUTH`
  (dotąd tylko ręcznie w `system.conf`). Zmiany po restarcie kamery. Wybór `go2rtc` jako programu RTSP był już w panelu.
- `www/cgi-bin/sysinfo.sh`: pasek karty microSD pokazywał 0 B, bo `df /tmp/sd` zwraca ostatni punkt montowania tego samego urządzenia (bind mounty), a nie `/tmp/sd`; teraz odczyt idzie po kolumnie `Use%`.
- `build.py`: `SHA256SUMS` zawiera sumy wszystkich modeli (wcześniej nadpisywał je ostatni zbudowany).

## Usunięte

| Obszar | Co |
|---|---|
| MQTT / Home Assistant | `bin/mqtt-config`, `mqtt-pub`, `mqtt-sub`, `mqttv4`, `lib/libwolfmqtt.so.*`, `etc/mqttv4.conf`, `etc/mqtt_advertise.conf`, `script/conf2mqtt.sh`, cały `script/mqtt_advertise/` (8 skryptów, w tym `mqtt_adv_homeassistant.sh`), strony `mqtt` i `mqtt_adv` panelu |
| Proxychains | `bin/proxychains4`, `lib/libproxychains4.so`, `etc/proxychains.conf`, `www/cgi-bin/proxy.sh`, gałąź w `bin/cloudAPI` |
| PTZ | `ptz.sh`, `preset.sh`, `script/ptz_presets.sh`, `etc/ptz_presets.conf`, `www/onvif/ptz_service` + 35 plików XML ONVIF (usługa PTZ i warianty `*_PTZ*`) |
| Stary panel | `www/css`, `www/js`, `www/img` (12 plików) i `www/pages` (17 plików) — zastąpione jednym `index.html.gz` |

Skrypty startowe nie próbują już uruchamiać MQTT (usunięty blok w `system.sh`, `check_mqtt` w `wd.sh`, gałęzie w `service.sh`,
w `check_conf.sh` i w CGI `service/reboot/reset/get_configs/set_configs`).

## Dodane

| Plik | Po co |
|---|---|
| `www/index.html.gz` | nowy panel (PL, ciemny, paski RAM/microSD); źródło: `src/panel/www/index.src.html` |
| `www/cgi-bin/sysinfo.sh` | RAM, swap, microSD, load, uptime dla pasków |
| `bin/espeak-ng` | statyczna binarka ARM `espeak-ng 1.52.0` (synteza mowy) |
| `bin/tts_resample` | WAV 22 kHz → PCM 16 kHz mono (format głośnika kamery); źródło: `src/tts/tts_resample.c` |
| `usr/share/espeak-ng-data/` | dane polskiego głosu (111 plików, ok. 0,8 MB) |
| `etc/hostname`, `etc/dropbear/.keep` | domyślna nazwa i pusty katalog na klucze hosta (generowane przy pierwszym starcie) |

## Dodane w wersji y21ga / rename

| Co | Opis |
|---|---|
| `script/fix_ssid.sh` | naprawa pierwszego bajtu SSID w `mtdblock7`; SSID z `FIX_SSID` w `system.conf` (puste = skrypt nic nie robi), zapis 1 bajtu tylko gdy reszta SSID się zgadza; wpis w domyślnym `CRONTAB` co 5 min; `docs/FIX_SSID.md` |
| `prepare_sd.py --fix-ssid` | wpisuje SSID z `--wifi-ssid` do `FIX_SSID` |
| rename `yi-hack` → `yi-cam` | katalog, skrypty, binarki (podmiana bajt w bajt), `lower_half_init.sh`; wyłączona aktualizacja z GitHuba (`fw_upgrade.sh` to atrapa, panel bez sekcji aktualizacji) |
| pakiet `y21ga` | `lower_half_init.sh` i `Factory/` z oficjalnego `y21ga_0.3.7.tgz` (`base/y21ga/`) |

## Dodane: podgląd w przeglądarce (opcjonalnie, domyślnie wyłączony)

| Co | Opis |
|---|---|
| `script/go2rtc_web.sh` | go2rtc na `:1984` (`stream.mp4?src=cam` / `cam_hd`) ze źródłem `h264grabber`, bez własnego RTSP/WebRTC, w pętli z restartem; start z `system.sh` gdy `GO2RTC_WEB=yes` |
| `system.sh` | wyjątek `/cgi-bin/snapshot.sh::` w `httpd.conf` gdy `SNAPSHOT_NOAUTH=yes`; start `go2rtc_web.sh` gdy `GO2RTC_WEB=yes` |
| `check_conf.sh`, `build.py` | domyślne klucze `SNAPSHOT_NOAUTH=no`, `GO2RTC_WEB=no` |
| `prepare_sd.py --web-camera` | ustawia oba klucze na `yes` w `system.conf` karty; `docs/GO2RTC_WEB.md` |

## Zmienione

| Plik | Zmiana |
|---|---|
| `script/system.sh`, `script/service.sh`, `script/check_conf.sh` | wycięte MQTT/Proxychains |
| `script/wd.sh` | wycięte `check_mqtt`; **nie ma** `check_factory_folder` (patrz niżej) |
| `www/cgi-bin/speak.sh` | silnik `espeak-ng` + `tts_resample` zamiast `nanotts`; jeden głos polski |
| `www/cgi-bin/links.sh` | linki do zdjęć bez `&watermark=yes` |
| `www/cgi-bin/get_configs.sh`, `set_configs.sh` | bez obsługi `mqtt` i `proxychains` (reszta bez zmian) |
| `www/cgi-bin/reboot.sh`, `reset.sh`, `service.sh` | bez MQTT / `mqttv4.conf` |
| `bin/cloudAPI` | bez gałęzi z proxychains |
| `etc/system.conf`, `etc/camera.conf`, `etc/defaults.tar.bz2` | domyślne wartości (patrz niżej), bez haseł; `defaults.tar.bz2` ma już tylko te dwa pliki |

## Domyślne wartości `system.conf` różne od oficjalnych

`TELNETD=no`, `FTPD=no`, `DISABLE_CLOUD=yes`, `REC_WITHOUT_CLOUD=yes`, `RTSP_ALT=alternative`, `RTSP_AUDIO=pcm`, `RTSP_STI=yes`,
`SPEAKER_AUDIO=yes`, `ONVIF_SYNOLOGY_NVR=yes`, `NTP_SERVER=time.google.com`, `TIMEZONE=CET-1CEST,M3.5.0,M10.5.0/3`,
`HTTPD_PORT=8080`, `CUSTOM_WATERMARK=yes`, `CRONTAB=* * * * * killall cloud 2>/dev/null`.

## Celowo NIE przeniesione z karty wzorcowej

- **stary `script/fix_ssid.sh`** (na stałe wpisany SSID, czyszczenie 16 bajtów): zastąpiony nową, ogólną wersją, patrz niżej i `docs/FIX_SSID.md`.
- **`check_factory_folder()` w `wd.sh`**: przywracał nazwę `Factory` po instalacji. Przy kolejnym starcie `lower_half_init.sh` widzi
  `Factory/factory_test.sh` i znów wchodzi w tryb fabryczny (zrzut flash + reboot) zamiast normalnego startu. W paczce `Factory`
  zmienia się w `Factory.done` i tak zostaje.
- **`lower_half_init.sh` z karty**: miał dwie lokalne zmiany (zapis `dispatch.log` na kartę przy każdym starcie, dodatkowy `unexport gpio198`).
  W paczce jest oficjalny plik bez zmian.
- **`bin/cloudAPI_real`**: kopia stockowego binarium, tworzona przez kamerę przy starcie (`system.sh`), więc nie jest potrzebna w paczce.
- Hasła, klucze hosta SSH, nazwa hosta, dane Wi-Fi, `Factory/configure_wifi.cfg`, zrzuty flash, logi, nagrania, swap, kopie zapasowe.

## Pozostałości, które świadomie zostały

Kod i pliki dla **innych modeli** (np. PTZ w `service.sh` i `status.json` wykonują się tylko dla r30gb/h51ga itd.;
w `wsd_simple_server/*.xml` są opisy ONVIF z PTZ) — nie są aktywne na y291ga.
