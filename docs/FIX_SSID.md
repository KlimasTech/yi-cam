# fix_ssid — naprawa SSID w partycji `conf` kamery

## Po co to jest

Zamknięty proces `dispatch` (oryginalny soft Yi) na części kamer psuje **pierwszy bajt SSID** zapisanego w partycji
`conf` (`/dev/mtdblock7`, offset 28) przy każdym starcie. Efekt: yi-hack łączy się z Wi‑Fi bez problemu (używa własnej
konfiguracji), ale aplikacja Yi myśli, że kamera nie jest skonfigurowana, i pokazuje ekran parowania / chiński kreator.
Skrypt `yi-cam/script/fix_ssid.sh` przywraca poprawny pierwszy bajt.

Na kamerze wzorcowej (y291ga, firmware 9.0.35) problem był zaobserwowany. Na **y21ga układ partycji nie był
sprawdzany** — dlatego skrypt jest domyślnie wyłączony i ma zabezpieczenia (niżej).

## Jak włączyć

Skrypt jest w paczce i ma wpis w cronie (co 5 minut), ale **nic nie robi, dopóki `FIX_SSID` jest puste**.

### Przy przygotowaniu karty (zalecane)

```
python prepare_sd.py --sd E:\ --wifi-ssid "NazwaSieci" --wifi-psk "HasloWiFi" --fix-ssid
```

`--fix-ssid` wpisuje SSID z `--wifi-ssid` do `FIX_SSID` w `yi-cam/etc/system.conf`.

### Ręcznie (karta już gotowa lub kamera działa)

1. W `yi-cam/etc/system.conf` ustaw (SSID dokładnie tak, jak w routerze, do 63 znaków):
   ```
   FIX_SSID=NazwaSieci
   ```
2. Sprawdź, że w tym samym pliku jest wpis crona (domyślnie jest):
   ```
   CRONTAB=* * * * * killall cloud 2>/dev/null\n*/5 * * * * sh /tmp/sd/yi-cam/script/fix_ssid.sh
   ```
   Kilka zadań cron rozdzielasz `\n` w jednej linii `CRONTAB=` — `system.sh` zapisuje to przez `echo -e`.
3. Wczytaj crona od razu (bez restartu kamery), po SSH:
   ```
   killall crond; crond -c /var/spool/cron/crontabs/
   ```
   Zmiana `CRONTAB` w `system.conf` bez tego zadziała dopiero po restarcie. Jeśli zmieniasz sam `FIX_SSID`,
   restart crona nie jest potrzebny — skrypt czyta plik przy każdym uruchomieniu.

### Wyłączenie

Wyczyść wartość (`FIX_SSID=`). Wpis crona może zostać.

## Jak działa i czym różni się od wersji „na stałe”

Wcześniejszy skrypt miał SSID wpisany na sztywno i czyścił 16 bajtów pola. Ta wersja:

- bierze SSID z `FIX_SSID` (nic o Twojej sieci nie ma w paczce),
- czyta wyłącznie przez `hexdump` (`dd bs=1 skip=N` na tej kamerze potrafi zwrócić przesunięty odczyt),
- **zapisuje tylko wtedy**, gdy wszystkie bajty SSID poza pierwszym są poprawne, a pierwszy jest zły — i wtedy zapisuje
  **jeden bajt** (nie czyści pola, minimalne zużycie flasha),
- gdy zawartość pola jest inna (np. inny układ partycji na innym modelu) — **nie zapisuje nic** i wpisuje to do logu,
- loguje do `/tmp/sd/fix_ssid.log` (przestaje dopisywać po 64 kB).

Zmienne do testów: `FIX_SSID_MTD` (plik zamiast `/dev/mtdblock7`), `FIX_SSID_OFFSET`, `FIX_SSID_VALUE`.
Przykład bezpiecznego testu na pliku:

```
FIX_SSID_MTD=/tmp/test.bin FIX_SSID_VALUE=TestSiec sh /tmp/sd/yi-cam/script/fix_ssid.sh
```

## Co sprawdzono

Logikę (poprawny SSID, zły 1. bajt, zła zawartość, puste pole, puste `FIX_SSID`, bajt niedrukowalny) uruchomiono na
`busybox` kamery wzorcowej na **pliku testowym**, nie na prawdziwym `mtdblock7`. Zapis do prawdziwej partycji tą nową
wersją nie był wykonywany.

## Limity

- Naprawia tylko SSID, nie hasło (jego offsetu nie zweryfikowano).
- SSID z samymi znakami ASCII; znaki wielobajtowe (np. polskie litery) są porównywane bajt po bajcie, więc też działają,
  ale pole ma 63 bajty, nie 63 znaki.
