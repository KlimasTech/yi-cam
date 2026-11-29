# Podgląd w przeglądarce: go2rtc + zdjęcie bez hasła (opcjonalnie)

Przeglądarka nie odtwarza RTSP, a panel kamery (`:8080`) wymaga hasła, którego nie da się przekazać z obcej strony
(np. własnego panelu sterowania w sieci lokalnej). Dlatego w firmware są dwa **wyłączone domyślnie** przełączniki
w `yi-cam/etc/system.conf`:

| Klucz | Domyślnie | Co robi |
|---|---|---|
| `GO2RTC_WEB` | `no` | przy starcie uruchamia `script/go2rtc_web.sh`: go2rtc na `:1984` z wideo H.264/MP4 dla przeglądarki |
| `SNAPSHOT_NOAUTH` | `no` | dopisuje do `httpd.conf` wyjątek `/cgi-bin/snapshot.sh::`: zdjęcie JPEG bez hasła (reszta panelu nadal z hasłem) |

Włączenie przy przygotowaniu karty: `python prepare_sd.py --sd E:\ ... --web-camera` (ustawia oba na `yes`).
Na działającej kamerze wystarczy zmienić wartości w `system.conf` i zrestartować kamerę.

## Adresy

- Wideo (640x360, lekkie): `http://ADRES:1984/api/stream.mp4?src=cam`. Pierwsze bajty po około 1 s, ok. 30 KB/s.
- Wideo (wysoka rozdzielczość, ciężej): `http://ADRES:1984/api/stream.mp4?src=cam_hd`
- Zdjęcie: `http://ADRES:8080/cgi-bin/snapshot.sh?res=low` (albo `res=high`), bez logowania.

## Bezpieczeństwo

Oba przełączniki **otwierają obraz z kamery bez hasła dla całej sieci lokalnej** (go2rtc nie ma tu logowania, API ma
`origin: "*"`). Włączaj tylko w zaufanej sieci/VLAN-ie. Zwykły RTSP (`:554`), panel i reszta CGI nadal wymagają hasła.

## Pamięć i stabilność

Kamera ma ok. 60 MB RAM. go2rtc zajmuje 6-10 MB, więc zostaje niewiele zapasu (jest swap). Skrypt:

- bierze obraz z `h264grabber` (jak natywny tryb go2rtc w yi-hack), a **nie** z serwera RTSP kamery. go2rtc nie
  potrafił się połączyć z `rtsp_server_yi` (ani przez `127.0.0.1`, ani przez adres LAN),
- wyłącza własny RTSP i WebRTC go2rtc, więc `RTSP_ALT=alternative` i port `:554` działają jak dotychczas,
- działa w pętli z restartem po 2 s (go2rtc 1.9.14 na arm raz padł z nil pointer przy rozłączeniu klienta; później
  nie udało się tego powtórzyć).

Gdy kamera zaczyna się restartować (OOM), ustaw `GO2RTC_WEB=no`.

## Weryfikacja

Sprawdzone na y291ga: strumień `stream.mp4` zwraca H.264 Main 640x360 (`ffprobe`), zdjęcie bez hasła zwraca 200,
a `/` i `get_configs.sh` nadal 401. **Odtwarzanie wideo w przeglądarce nie było sprawdzone** (przeglądarka testowa nie
dekodowała żadnego wideo); restart kamery z włączonymi przełącznikami też nie.
