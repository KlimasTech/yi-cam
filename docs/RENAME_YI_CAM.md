# Wariant y21ga i rename yi-hack → yi-cam

Pakiet `dist/yi-cam-y21ga-0.3.7.zip` (i `.tar.gz`) jest dla **Yi 1080p Home y21ga**: SN `IFUS…`, firmware stock `9.0.19*`
(tabela zgodności upstream: `9.0.19*` + `IFUS` → `y21ga`; wydanie 0.3.7 jest najnowsze).
Oficjalne `y21ga_0.3.7.tgz` różni się od `y291ga_0.3.7.tgz` tylko trzema plikami (`model_suffix`, `lower_half_init.sh`,
`etc/defaults.tar.bz2` — ten sam w treści), więc wszystkie zmiany yi-cam (usunięte MQTT/Proxychains/PTZ, panel PL, TTS, domyślna
konfiguracja) przeniesiono 1:1, a `lower_half_init.sh` i `Factory/` pochodzą z oficjalnego `y21ga` (`base/y21ga/`).

Folder firmware na karcie to **`yi-cam`** (nie `yi-hack`). `build.py` zamienia nazwę w całej paczce:
- skrypty, shebangi (`#!/tmp/sd/yi-cam/bin/busybox`), CGI, `lower_half_init.sh`: `yi-hack`→`yi-cam`, `YI_HACK*`→`YI_CAM*`, `Yi Hack`→`Yi Cam`
  (hostname domyślny, usługa mDNS `_yi-cam._tcp`);
- binarki (12 plików: `dropbearmulti`, `imggrabber`, `ipc_cmd`, `onvif_*`, `wsd_simple_server`, `libwolfssl`, `libjq`, `mdnsd`, `sftp-server`):
  podmiana **bajt w bajt** (ta sama długość pliku). Ścieżki dostają podwójny ukośnik (`/tmp/sd/yi-cam//bin/x` — poprawna ścieżka POSIX),
  ścieżki kompilacji w debug-stringach też zamienione;
- **wyłączona aktualizacja z GitHuba** (`www/cgi-bin/fw_upgrade.sh` to atrapa, w panelu usunięta sekcja „Aktualizacja firmware”):
  oficjalne wydania rozpakowują się do katalogu `yi-hack` i zepsułyby kartę. Nową wersję wgrywasz nową paczką.
- `verify.py` sprawdza, że w nazwach plików i w treści (także w `.gz`/`.bz2`) nie ma już `yi-hack`.

Nie sprawdzono na prawdziwej kamerze (pierwszy start y21ga, pierwsze uruchomienie po renamie, działanie binarek z podmienionymi
stringami). Instalator robi zrzut flash do `backup/` — zachowaj go.
