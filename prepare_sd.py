#!/usr/bin/env python3
"""Przygotowanie karty SD z firmware yi-cam.

Rozpakowuje paczkę na kartę (FAT32, najlepiej 8-32 GB, Class 10) i wpisuje dane, których
nie ma w paczce: hasła, nazwę hosta oraz (opcjonalnie) sieć Wi-Fi.

Przykład (Windows):
  python prepare_sd.py --sd E:\\ --wifi-ssid "MojaSiec" --wifi-psk "haslo"
  python prepare_sd.py --sd E:\\ --password "Tajne123" --hostname yi-cam-salon

Bez --password skrypt wygeneruje losowe hasło i wypisze je na końcu (zapisz je!).
Nic nie jest wysyłane do internetu; skrypt używa tylko biblioteki standardowej.
"""
import argparse, os, re, secrets, shutil, string, sys, tarfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")


def find_package(explicit):
    if explicit:
        return explicit
    cands = sorted((f for f in os.listdir(DIST) if f.endswith(".zip") and f.startswith("yi-cam-") and "na-karte" not in f),
                   key=lambda f: os.path.getmtime(os.path.join(DIST, f)))
    if not cands:
        sys.exit("Brak paczki w dist/ - uruchom najpierw: python build.py")
    return os.path.join(DIST, cands[-1])


def set_conf(path, key, value):
    s = open(path, encoding="utf8", newline="").read()
    if re.search(r"(?m)^%s=" % re.escape(key), s):
        s = re.sub(r"(?m)^%s=.*$" % re.escape(key), lambda m: "%s=%s" % (key, value), s)
    else:
        s = s.rstrip("\n") + "\n%s=%s\n" % (key, value)
    open(path, "w", encoding="utf8", newline="").write(s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sd", required=True, help="litera/ścieżka karty SD, np. E:\\ albo /media/karta")
    ap.add_argument("--package", help="plik .zip lub .tar.gz (domyślnie najnowszy z dist/)")
    ap.add_argument("--password", help="hasło panelu WWW/RTSP/ONVIF oraz roota (SSH)")
    ap.add_argument("--username", default="admin", help="użytkownik panelu (domyślnie admin)")
    ap.add_argument("--hostname", help="nazwa hosta kamery (domyślnie yi-cam-XXXX)")
    ap.add_argument("--wifi-ssid", help="nazwa sieci Wi-Fi 2,4 GHz (zapis do kamery przy pierwszym uruchomieniu)")
    ap.add_argument("--wifi-psk", help="hasło Wi-Fi")
    ap.add_argument("--yes", action="store_true", help="nie pytaj o potwierdzenie")
    ap.add_argument("--web-camera", action="store_true",
                    help="podglad w przegladarce: go2rtc na :1984 (wideo) i zdjecie bez hasla (GO2RTC_WEB, SNAPSHOT_NOAUTH w system.conf; patrz docs/GO2RTC_WEB.md)")
    ap.add_argument("--fix-ssid", action="store_true",
                    help="włącz fix_ssid.sh: wpisz SSID z --wifi-ssid do FIX_SSID w system.conf (patrz docs/FIX_SSID.md)")
    a = ap.parse_args()
    if a.fix_ssid and not a.wifi_ssid:
        sys.exit("--fix-ssid wymaga --wifi-ssid (to SSID, który skrypt ma pilnować)")
    if a.fix_ssid and len(a.wifi_ssid) > 63:
        sys.exit("--fix-ssid: SSID może mieć najwyżej 63 znaki")

    sd = os.path.abspath(a.sd)
    if not os.path.isdir(sd):
        sys.exit("Nie ma takiego katalogu: " + sd)
    if bool(a.wifi_ssid) != bool(a.wifi_psk):
        sys.exit("Podaj jednocześnie --wifi-ssid i --wifi-psk")
    for v in (a.wifi_ssid, a.wifi_psk):
        if v and (len(v) > 63 or "\\" in v or '"' in v):
            sys.exit("SSID/hasło Wi-Fi: max 63 znaki, bez \\ i \"")
    for v in (a.password,):
        if v and re.search(r"[\\\"'`$&|;<>\s]", v):
            sys.exit("Hasło nie może zawierać spacji ani znaków: \\ \" ' ` $ & | ; < >")

    pkg = find_package(a.package)
    existing = [x for x in os.listdir(sd) if not x.startswith("System Volume") and x not in ("$RECYCLE.BIN",)]
    print("Paczka :", pkg)
    print("Karta  :", sd, "(%d elementów w korzeniu)" % len(existing))
    if existing and not a.yes:
        print("UWAGA: na karcie są już pliki. Pliki z paczki zostaną nadpisane (reszta zostaje).")
    if not a.yes and input("Kontynuować? [t/N] ").strip().lower() not in ("t", "tak", "y", "yes"):
        sys.exit("Przerwano.")

    if pkg.endswith(".zip"):
        with zipfile.ZipFile(pkg) as z:
            z.extractall(sd)
    else:
        with tarfile.open(pkg) as t:
            t.extractall(sd)

    conf = os.path.join(sd, "yi-cam", "etc", "system.conf")
    password = a.password or "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
    set_conf(conf, "USERNAME", a.username)
    set_conf(conf, "PASSWORD", password)
    set_conf(conf, "SSH_PASSWORD", password)
    if a.web_camera:
        set_conf(conf, "GO2RTC_WEB", "yes")
        set_conf(conf, "SNAPSHOT_NOAUTH", "yes")
        print("web-camera: WLACZONY (go2rtc :1984 bez hasla + zdjecie bez hasla; tylko siec lokalna)")
    if a.fix_ssid:
        set_conf(conf, "FIX_SSID", a.wifi_ssid)
        print("fix_ssid: WŁĄCZONY dla SSID '%s' (FIX_SSID w system.conf, cron co 5 min)" % a.wifi_ssid)
    host = a.hostname or "yi-cam-" + secrets.token_hex(2)
    if not re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?", host):
        sys.exit("Nieprawidłowa nazwa hosta")
    open(os.path.join(sd, "yi-cam", "etc", "hostname"), "w", newline="\n").write(host + "\n")

    fdir = os.path.join(sd, "Factory")
    if a.wifi_ssid:
        open(os.path.join(fdir, "configure_wifi.cfg"), "w", newline="\n").write(
            "wifi_ssid=%s\nwifi_psk=%s\n" % (a.wifi_ssid, a.wifi_psk))
        print("Wi-Fi  : zapisano Factory/configure_wifi.cfg (SSID %s)" % a.wifi_ssid)
    else:
        print("Wi-Fi  : nie ustawiano - kamera musi być już połączona z siecią (np. z aplikacją Yi)")
    print()
    print("Gotowe. Dane logowania do tej kamery:")
    print("  panel   : http://<adres-ip-kamery>:8080   użytkownik: %s" % a.username)
    print("  hasło   : %s   (panel, RTSP, ONVIF i SSH root)" % password)
    print("  host    : %s" % host)
    print("Zapisz hasło - nie ma go w żadnym innym miejscu poza kartą (yi-cam/etc/system.conf).")


if __name__ == "__main__":
    main()
