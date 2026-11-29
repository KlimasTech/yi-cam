# Mowa na kamerze (TTS) — jak zbudowano

Cel: polski głos działający wyłącznie na kamerze (60 MB RAM, ARMv7 hard-float, musl 1.1.16 w systemie kamery).

## Silnik

`espeak-ng 1.52.0` skompilowany **statycznie** na stacji roboczej (Debian trixie, `gcc-arm-linux-gnueabihf`, `g++-arm-linux-gnueabihf`):

```
./autogen.sh
./configure --host=arm-linux-gnueabihf CC=arm-linux-gnueabihf-gcc CXX=arm-linux-gnueabihf-g++ \
  --without-async --without-mbrola --without-sonic --without-pcaudio --without-speechplayer \
  --disable-shared --enable-static CFLAGS="-O2 -mfpu=neon -mfloat-abi=hard" CXXFLAGS="-O2 -mfpu=neon -mfloat-abi=hard" LDFLAGS="-static -s"
make src/espeak-ng
arm-linux-gnueabihf-g++ -O2 -static -s -o espeak-ng-arm src/espeak-ng.o src/.libs/libespeak-ng.a -lpthread -lm
```

Binarka statyczna (790 kB) nie zależy od biblioteki `musl` kamery — wcześniejsza próba z paczką Alpine (dynamiczna, musl 1.2) i własnym loaderem
kończyła się utratą łączności z kamerą. Test: `qemu-arm-static` na hoście, potem wywołanie na kamerze.

Dane: tylko polski głos z pakietu `espeak-ng-data` 1.52.0 (`phontab`, `phonindex`, `phondata`, `phondata-manifest`, `intonations`, `pl_dict`, `lang/zlw/pl`, `voices/!v`; razem ok. 0,8 MB),
umieszczone w `yi-hack/usr/share/espeak-ng-data`.

## Przetwarzanie dźwięku

Głośnik kamery oczekuje PCM `s16le`, 16 kHz, mono. `espeak-ng --stdout` zwraca WAV 22,05 kHz, więc `tts_resample`
(`tts_resample.c`, interpolacja liniowa) zamienia go na surowy PCM. Kompilacja:

```
arm-linux-gnueabihf-gcc -O2 -static -s -o tts_resample tts_resample.c
```

## Wywołanie z panelu

`speak.sh` (CGI): tekst z POST → `espeak-ng --path=/tmp/sd/yi-hack/usr/share -v pl -s 150 --stdout | tts_resample > /tmp/sd/speak.pcm` →
`speaker on` → `pcmvol -G <dB> > /tmp/audio_in_fifo` → `speaker off`. Parametr `lang` jest ignorowany (jedyny głos to polski).
Zużycie pamięci przy syntezie krótkiego zdania na kamerze wzorcowej było pomijalne (RAM dostępny ok. 15 MB przed i po).

## Ograniczenia

- Głos syntetyczny (formantowy), wyraźnie gorszy od Pipera/neuronowych.
- Nie testowano długich tekstów (limit praktyczny: kilka zdań), liczb, skrótów ani znaków spoza polskiego alfabetu.
- Licencja espeak-ng: GPL-3.0.
