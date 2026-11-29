# yi-cam — firmware yi-hack z polskim panelem dla kamery Yi (y21ga; y291ga też się buduje)

Gotowa paczka instalacyjna zbudowana na podstawie karty SD działającej kamery
(Yi 1080p Home, model **y291ga**, firmware stockowy **9.0.35**, yi-hack-Allwinner-v2 **0.3.7**).
Po wgraniu na kartę kamera dostaje ten sam firmware i ten sam panel WWW, który działa na kamerze wzorcowej,
ale **bez** haseł, danych Wi-Fi, kluczy SSH i innych danych konkretnego egzemplarza.

> Stan sprawdzenia: paczka przeszła kontrole automatyczne (patrz niżej), ale **nie była jeszcze
> uruchomiona na świeżej kamerze ani po restarcie kamery wzorcowej**. Pierwszą instalację
> zrób na kamerze, której zawartość możesz stracić, i miej zrzut flash (robi go sam instalator).

## Wariant y21ga i rename yi-hack → yi-cam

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

## Pobieranie

Gotowe paczki (zip = zawartość korzenia karty SD) są w katalogu `dist/` oraz w sekcji **Releases**:

| Plik | Dla kamery |
|---|---|
| `yi-cam-y21ga-0.3.7.zip` | Yi 1080p Home **y21ga** (SN `IFUS…`/`BFUS…`/`RFUS…`, firmware stock `9.0.19*`) |
| `yi-cam-y291ga-0.3.7.zip` | Yi 1080p Home **y291ga** (SN `QFUS…`/`RFUS…`, firmware stock `9.0.35*`) |

Wybór paczki zależy od **firmware stockowego i prefiksu SN razem** — nie od nazwy „Yi 1080p Home”. Zła paczka nie ruszy kamery
albo może ją zablokować. Sprawdź tabelę zgodności w [upstream](https://github.com/roleoroleo/yi-hack-Allwinner-v2#supported-cameras).
Sumy kontrolne: `dist/SHA256SUMS`.

## fix_ssid (opcjonalna naprawa SSID dla aplikacji Yi)

Skrypt `yi-cam/script/fix_ssid.sh` jest w firmware, a wpis w cronie w domyślnym `CRONTAB`, ale **jest wyłączony**, dopóki w
`yi-cam/etc/system.conf` nie ustawisz `FIX_SSID=NazwaSieci` (albo nie użyjesz `prepare_sd.py ... --fix-ssid`).
Opis, zabezpieczenia i ręczna instalacja: [docs/FIX_SSID.md](docs/FIX_SSID.md).

## Co jest w środku

| Element | Opis |
|---|---|
| `yi-cam/` | firmware yi-hack 0.3.7 (katalog i wszystkie ścieżki przemianowane na yi-cam): skrypty, binaria, RTSP (go2rtc/h264grabber), ONVIF, FTP, cron, timelapse |
| panel WWW | jeden plik `www/index.html.gz`: ciemny, po polsku, paski RAM/microSD, port 8080 |
| mowa (TTS) | `espeak-ng` z polskim głosem, działa na kamerze, bez serwerów zewnętrznych |
| `Factory/` | instalator z oficjalnego wydania (patch flash `/backup/init.sh`, zrzut flash, Wi-Fi) |
| `lower_half_init.sh` | oficjalny, bez zmian |

Usunięte względem oficjalnego yi-hack: **MQTT i Home Assistant, Proxychains, PTZ, stary panel** (css/js/pages/img).
Z panelu usunięto też pozycje AI, wykrywania twarzy i śledzenia ruchu oraz wykrywanie ruchu (ta kamera ich nie obsługuje;
kod w firmware został, ale panel ich nie wystawia).
Szczegóły: [CHANGES.md](CHANGES.md). Co leży na karcie wzorcowej i co z tego trafiło do paczki:
[docs/SD_CARD_INVENTORY.md](docs/SD_CARD_INVENTORY.md).

## Domyślne ustawienia paczki

- Chmura Yi **wyłączona** (`DISABLE_CLOUD=yes`, proces `cloud` zabijany co minutę przez cron).
- RTSP: tryb `alternative` (najmniej pamięci), dźwięk PCM, wysoka rozdzielczość.
- NTP: `time.google.com`, strefa `CET-1CEST` (Polska) — zmienisz w panelu, zakładka Sieć.
- Panel na porcie **8080**, SSH na 22, RTSP na 554. **Telnet i FTP wyłączone.**
- Logo/znak wodny stocka zastąpiony pustym obrazem (`CUSTOM_WATERMARK=yes`). Link do zdjęcia w panelu **nie** dodaje `watermark=yes`
  (to parametr, który dokładał drugi znacznik daty na zdjęciach).
- Hasła **puste** w samej paczce — ustawia je `prepare_sd.py` (patrz niżej). Nie używaj paczki z pustymi hasłami w sieci.

## Instalacja na nowej kamerze

Wymagania: karta microSD FAT32 (8–32 GB, Class 10), kamera y21ga z firmware stockowym 9.0.19 (dla y291ga: 9.0.35),
Python 3 na komputerze (tylko biblioteka standardowa).

1. Włóż kartę do czytnika, sformatuj jako **FAT32**.
2. Przygotuj kartę (podaj literę dysku karty):
   ```
   python prepare_sd.py --sd E:\ --wifi-ssid "NazwaSieci" --wifi-psk "HasloWiFi" --hostname yi-cam-salon
   ```
   - bez `--password` skrypt wygeneruje losowe hasło i wypisze je na końcu (to hasło panelu, RTSP, ONVIF i SSH roota),
   - Wi-Fi to sieć **2,4 GHz**; bez `--wifi-*` kamera musi być już połączona z siecią (np. przez aplikację Yi),
   - paczkę możesz też rozpakować ręcznie (`dist/*.zip` na korzeń karty), ale wtedy ustaw hasła w `yi-cam/etc/system.conf`.
3. Włóż kartę do wyłączonej kamery i włącz zasilanie.
4. Kamera sama zastosuje patch (Factory), zrobi zrzut flash do `backup/` (ok. 8 MB) i **zrestartuje się** — to potrwa kilka minut.
   Nie wyjmuj karty. Gdy folder `Factory` zmieni nazwę na `Factory.done`, instalacja jest gotowa.
5. Znajdź adres IP kamery (router/DHCP) i wejdź na `http://ADRES:8080` (użytkownik `admin`).

Karta musi **zostać w kamerze na stałe** — cały firmware yi-hack żyje na karcie, nie we flash.

## Odzyskiwanie / odinstalowanie

- Instalator zmienia `/backup/init.sh` tak, że źródłuje `/tmp/sd/lower_half_init.sh`, a przy braku pliku wraca do stockowego
  `/home/app/lower_half_init.sh`. Teoretycznie wyjęcie karty daje więc stock, **ale tego nie sprawdzano** (na innej kamerze
  brak pełnej karty wyglądał jak awaria) — nie traktuj tego jako gwarancji.
- Zrzut wszystkich partycji flash (`backup/mtdblock*.bin`) powstaje przy pierwszym uruchomieniu na karcie — **zachowaj go**
  (potrzebny do ewentualnego unbricku; nie ma go w paczce, bo jest unikalny dla każdej kamery).
- Reset fabryczny z panelu (Konserwacja) przywraca `camera.conf` i `system.conf` z `etc/defaults.tar.bz2`.

## Budowanie paczki od nowa

```
python build.py y21ga   # payload/ + base/y21ga  ->  dist/yi-cam-y21ga-0.3.7.zip i .tar.gz + SHA256SUMS (też: y291ga)
python verify.py y21ga # skan sekretów, składnia 43 skryptów, zgodność zip/tar, test prepare_sd.py
```

Układ projektu:

```
payload/   drzewo yi-hack/ z karty wzorcowej (bez sekretów i danych urządzenia)
base/<model>  Factory/ i lower_half_init.sh z oficjalnego wydania 0.3.7 danego modelu (rename yi-hack->yi-cam robi build.py)
src/panel  źródło panelu (index.src.html) + build.py -> index.html.gz   (node --check dist/check.js)
src/tts    speak.sh (CGI) i tts_resample.c (WAV 22 kHz -> PCM 16 kHz mono)
build.py   składa paczkę; zdejmuje z payloadu rzeczy generowane przez kamerę, wpisuje domyślną konfigurację
```

`espeak-ng` jest binarką statyczną ARM (kompilacja krzyżowa `arm-linux-gnueabihf-gcc`, `espeak-ng 1.52.0`, dane
tylko polskie). Źródła i opis kompilacji: `src/tts/README.md`.

## Co sprawdzono, a czego nie

Sprawdzone (`verify.py` i ręcznie na kamerze wzorcowej):
- zip i tar.gz mają tę samą zawartość (408 plików), w paczce nie ma haseł, SSID, nazwy hosta ani kluczy hosta SSH,
- 43 skrypty `sh` przechodzą `sh -n`,
- `prepare_sd.py` poprawnie wpisuje hasło, hostname i Wi-Fi,
- panel, zapis ustawień, TTS (polski głos) i zdjęcia działają na kamerze wzorcowej.

**Niesprawdzone:**
- start świeżej kamery z tej paczki oraz restart kamery wzorcowej po zmianach w `system.sh`/`wd.sh`,
- inne modele niż y21ga i y291ga (y211ga/y213ga mają inne paczki bazowe — nie używaj tej paczki),
- pierwsze uruchomienie przy pustej flash-ce (zakłada stock 9.0.35 jak na kamerze wzorcowej).

## Licencje i źródła

Kod projektu: MIT (plik `LICENSE`).

Bazą jest [roleoroleo/yi-hack-Allwinner-v2](https://github.com/roleoroleo/yi-hack-Allwinner-v2) (licencja MIT);
oficjalny plik wydania `y291ga_0.3.7.tgz` miał sumę SHA-256 `1c337eb679aac67bddf5693f3a906998f56c3e4c655116d6bf529d03f32e4446`.
`espeak-ng` jest na licencji GPL-3.0 (kod i dane polskie w paczce pochodzą z wydania 1.52.0). Modyfikacja firmware
kamery jest na własną odpowiedzialność użytkownika.
