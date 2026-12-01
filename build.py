#!/usr/bin/env python3
"""Buduje paczkę instalacyjną yi-cam (firmware yi-hack, katalog na karcie: yi-cam, + panel PL) dla kamery Yi.

Wejście : payload/   - drzewo plików z karty SD działającej kamery (bez sekretów i danych urządzenia)
          base/      - pliki z oficjalnego wydania yi-hack 0.3.7 (Factory/, lower_half_init.sh)
Wyjście : dist/yi-cam-<model>-<wersja>.zip i .tar.gz + SHA256SUMS  (zawartość = korzeń karty SD)

Użycie  : python build.py [y21ga|y211ga|y291ga]     (domyślnie y21ga)
          Katalog firmware na karcie to ZAWSZE yi-cam (rename yi-hack -> yi-cam w skryptach i binariach).
Hasła i dane Wi-Fi NIE trafiają do paczki - wpisuje je prepare_sd.py podczas przygotowania karty.
"""
import bz2, gzip, hashlib, io, os, re, shutil, stat, subprocess, sys, tarfile, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
PAYLOAD = os.path.join(ROOT, "payload")
MODEL = sys.argv[1] if len(sys.argv) > 1 else "y21ga"
# prywatne wzorce do wykrycia w paczce (SSID, hasla, nazwy hostow) - plik poza repo (.gitignore)
_sf = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".secrets-scan.txt")
SECRETS = [l.strip() for l in open(_sf, encoding="utf8")] if os.path.exists(_sf) else []
SECRETS = [x for x in SECRETS if x and not x.startswith("#")]
assert MODEL in ("y21ga", "y211ga", "y291ga"), MODEL
BASE = os.path.join(ROOT, "base", MODEL)
BUILD = os.path.join(ROOT, "build", "sd")
DIST = os.path.join(ROOT, "dist")
VERSION = "0.3.7"
NAME = "yi-cam-%s-%s" % (MODEL, VERSION)

SYSTEM_CONF = """HTTPD=yes
TELNETD=no
SSHD=yes
FTPD=no
BUSYBOX_FTPD=no
MDNSD=yes
DISABLE_CLOUD=yes
REC_WITHOUT_CLOUD=yes
RTSP=yes
RTSP_ALT=alternative
RTSP_STREAM=high
RTSP_AUDIO=pcm
RTSP_STI=yes
SPEAKER_AUDIO=yes
SNAPSHOT=yes
SNAPSHOT_VIDEO=no
SNAPSHOT_LOW=no
SNAPSHOT_NOAUTH=no
GO2RTC_WEB=no
TIMELAPSE=no
TIMELAPSE_FTP=no
TIMELAPSE_FTP_SAME_NAME=no
TIMELAPSE_DT=60
TIMELAPSE_VDT=
ONVIF=yes
ONVIF_WSDD=yes
ONVIF_PROFILE=high
ONVIF_NETIF=wlan0
ONVIF_WM_SNAPSHOT=no
ONVIF_AUDIO_BC=AAC
ONVIF_ENABLE_MEDIA2=yes
ONVIF_FAULT_IF_UNKNOWN=no
ONVIF_FAULT_IF_SET=no
ONVIF_SYNOLOGY_NVR=yes
TIME_OSD=no
NTPD=yes
NTP_SERVER=time.google.com
SWAP_FILE=yes
SWAP_SWAPPINESS=15
KERNEL_TUNING=yes
RTSP_PORT=554
HTTPD_PORT=8080
USERNAME=admin
PASSWORD=
SSH_PASSWORD=
TIMEZONE=CET-1CEST,M3.5.0,M10.5.0/3
EVENTS_TIME=autodetect
FREE_SPACE=0
FTP_UPLOAD=no
FTP_HOST=
FTP_DIR=
FTP_DIR_TREE=no
FTP_USERNAME=
FTP_PASSWORD=
FTP_FILE_DELETE_AFTER_UPLOAD=yes
CRONTAB=* * * * * killall cloud 2>/dev/null\\n*/5 * * * * sh /tmp/sd/yi-hack/script/fix_ssid.sh
FIX_SSID=
DEBUG_LOG=no
STATIC_IP=
STATIC_MASK=
STATIC_GW=
STATIC_DNS1=
STATIC_DNS2=
CUSTOM_WATERMARK=yes
"""

CAMERA_CONF = """SWITCH_ON=yes
SAVE_VIDEO_ON_MOTION=yes
SENSITIVITY=low
SOUND_DETECTION=no
SOUND_SENSITIVITY=80
LED=yes
ROTATE=no
IR=yes
"""

CLOUDAPI = """#!/bin/sh

CONF_FILE="etc/system.conf"

YI_HACK_PREFIX="/tmp/sd/yi-hack"

get_config()
{
    key=$1
    grep $1 $YI_HACK_PREFIX/$CONF_FILE | cut -d "=" -f2
}

if [[ $(get_config DISABLE_CLOUD) == "yes" ]] ; then
    $YI_HACK_PREFIX/bin/cloudAPI_fake "$@"
else
    $YI_HACK_PREFIX/bin/cloudAPI_real "$@"
fi
"""


FW_UPGRADE_STUB = r"""#!/bin/sh
# yi-cam: aktualizacja z GitHuba jest wylaczona. Oficjalne wydania rozpakowuja sie do
# katalogu o starej nazwie, a w yi-cam firmware zyje w yi-cam, wiec taka aktualizacja
# zepsulaby karte. Nowa wersje wgrywa sie nowa paczka yi-cam na karte.
printf "Content-type: application/json\r\n\r\n"
printf '{"error":"true","message":"disabled"}'
"""

OLD, NEW = "yi-hack", "yi-cam"


def rename_text(d):
    d = d.replace(b"yi-hack", b"yi-cam").replace(b"YI_HACK", b"YI_CAM")
    d = d.replace(b"Yi Hack", b"Yi Cam").replace(b"yi_hack", b"yi_cam").replace(b"Yi-Hack", b"Yi-Cam")
    return d


def rename_binary(d):
    # ta sama dlugosc bajtow (7): sciezki dostaja podwojny ukosnik (/tmp/sd/yi-cam//bin/x) - poprawne w POSIX
    d = re.sub(rb"yi-hack(?=-Allwinner)", b"yi-cam-", d)   # tylko sciezki kompilacji (debug)
    d = d.replace(b"yi-hack", b"yi-cam/")
    d = d.replace(b"Yi Hack", b"Yi Cam" + bytes([0]))   # tekst pomocy, za nim i tak jest NUL
    return d


def rename_to_yicam(build):
    """Katalog yi-hack -> yi-cam oraz zamiana nazwy we wszystkich plikach paczki."""
    os.rename(os.path.join(build, OLD), os.path.join(build, NEW))
    n_text = n_bin = 0
    for dp, dn, fn in os.walk(build):
        for f in fn:
            p = os.path.join(dp, f)
            d = open(p, "rb").read()
            if not re.search(rb"yi[-_ ]hack", d, re.I):
                continue
            is_bin = d[:4] == bytes([127]) + b"ELF" or bytes([0]) in d[:8192]
            nd = rename_binary(d) if is_bin else rename_text(d)
            assert len(nd) == len(d) or not is_bin, p
            open(p, "wb").write(nd)
            if is_bin:
                n_bin += 1
            else:
                n_text += 1
    log("rename yi-hack -> yi-cam: plikow tekstowych %d, binarnych %d" % (n_text, n_bin))


def log(*a):
    print(*a, flush=True)


def write(path, text, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(text)


def patch_wd(path):
    s = open(path, encoding="utf8", newline="").read().replace("\r\n", "\n")
    s, n1 = re.subn(r"check_factory_folder\(\)\n\{.*?\n\}\n\n", "", s, count=1, flags=re.S)
    s, n2 = re.subn(r"\n[ \t]*check_factory_folder\n", "\n", s)
    assert n1 == 1 and n2 == 1, "wd.sh: nie znaleziono check_factory_folder"
    write(path, s)


def main():
    shutil.rmtree(os.path.join(ROOT, "build"), ignore_errors=True)
    shutil.copytree(PAYLOAD, BUILD)
    # korzeń karty: pliki bazowe z oficjalnego wydania (instalator Factory + lower_half_init.sh)
    for item in os.listdir(BASE):
        s, d = os.path.join(BASE, item), os.path.join(BUILD, item)
        shutil.copytree(s, d) if os.path.isdir(s) else shutil.copy2(s, d)
    y = os.path.join(BUILD, "yi-hack")
    # pliki generowane przez kamerę przy starcie
    for rel in ("bin/cloudAPI_real",):
        p = os.path.join(y, rel)
        if os.path.exists(p):
            os.remove(p)
    write(os.path.join(y, "bin", "cloudAPI"), CLOUDAPI)
    patch_wd(os.path.join(y, "script", "wd.sh"))
    # konfiguracja domyślna (bez haseł, bez danych urządzenia)
    write(os.path.join(y, "etc", "system.conf"), SYSTEM_CONF)
    write(os.path.join(y, "etc", "camera.conf"), CAMERA_CONF)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:bz2") as t:
        for n, txt in (("camera.conf", CAMERA_CONF), ("system.conf", SYSTEM_CONF)):
            data = rename_text(txt.encode())
            ti = tarfile.TarInfo(n); ti.size = len(data); ti.mode = 0o644
            t.addfile(ti, io.BytesIO(data))
    open(os.path.join(y, "etc", "defaults.tar.bz2"), "wb").write(buf.getvalue())
    write(os.path.join(y, "etc", "hostname"), "yi-cam" + chr(10))
    os.makedirs(os.path.join(y, "etc", "dropbear"), exist_ok=True)
    open(os.path.join(y, "etc", "dropbear", ".keep"), "w").close()
    # katalog dla nagrań
    os.makedirs(os.path.join(BUILD, "record"), exist_ok=True)
    # model docelowy + panel zbudowany ze źródeł (src/panel) + wyłączona aktualizacja z GitHuba
    write(os.path.join(y, "model_suffix"), MODEL + chr(10))
    subprocess.run([sys.executable, os.path.join(ROOT, "src", "panel", "scripts", "build.py")], check=True)
    shutil.copy2(os.path.join(ROOT, "src", "panel", "dist", "index.html.gz"), os.path.join(y, "www", "index.html.gz"))
    write(os.path.join(y, "www", "cgi-bin", "fw_upgrade.sh"), FW_UPGRADE_STUB)
    rename_to_yicam(BUILD)

    # --- kontrole przed spakowaniem ---
    bad = re.compile(r"(mqtt|proxychain|laser|ptz_presets" + "".join("|" + re.escape(x) for x in SECRETS) + r")", re.I)
    problems = []
    for dp, dn, fn in os.walk(BUILD):
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, BUILD).replace(os.sep, "/")
            if bad.search(rel):
                problems.append("nazwa: " + rel)
            if f.endswith((".sh", ".conf", ".xml", ".json", ".js")) or f == "cloudAPI":
                txt = open(p, encoding="utf8", errors="ignore").read()
                for m in bad.finditer(txt):
                    ctx = txt[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
                    if "ptz" in m.group(0).lower() and rel in ("yi-cam/script/service.sh", "yi-cam/www/cgi-bin/status.json") or "wsd_simple_server" in rel:
                        continue  # kod modelowy dla innych kamer (PTZ), nieaktywny na y21ga/y291ga
                    problems.append("tresc %s: ...%s..." % (rel, ctx))
    if problems:
        log("UWAGA - znaleziono pozostalosci:")
        for p in problems:
            log("  ", p)
        sys.exit(1)

    # --- pakowanie ---
    os.makedirs(DIST, exist_ok=True)
    files = []
    for dp, dn, fn in os.walk(BUILD):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            files.append((p, os.path.relpath(p, BUILD).replace(os.sep, "/")))
    zpath = os.path.join(DIST, NAME + ".zip")
    tpath = os.path.join(DIST, NAME + ".tar.gz")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p, rel in files:
            zi = zipfile.ZipInfo(rel, date_time=(2026, 11, 28, 0, 0, 0))
            zi.external_attr = 0o755 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, open(p, "rb").read())
    with tarfile.open(tpath, "w:gz", compresslevel=9) as t:
        def flt(ti):
            ti.mode = 0o777 if ti.isdir() or True else ti.mode
            ti.uid = ti.gid = 0; ti.uname = ti.gname = "root"; ti.mtime = 1796000000
            return ti
        for p, rel in files:
            t.add(p, arcname=rel, filter=flt, recursive=False)
    sums = []
    for pth in (zpath, tpath):
        h = hashlib.sha256(open(pth, "rb").read()).hexdigest()
        sums.append("%s  %s" % (h, os.path.basename(pth)))
        log("%-40s %8.1f kB  sha256 %s" % (os.path.basename(pth), os.path.getsize(pth) / 1024, h[:16]))
    # SHA256SUMS zbiera wpisy wszystkich modeli (nie nadpisuje sum innych paczek)
    sf = os.path.join(DIST, "SHA256SUMS")
    mine = (os.path.basename(zpath), os.path.basename(tpath))
    prev = open(sf, encoding="utf8").read().splitlines() if os.path.exists(sf) else []
    prev = [l for l in prev if l.strip() and l.split("  ")[-1] not in mine]
    write(sf, "\n".join(sorted(prev + sums, key=lambda l: l.split("  ")[-1])) + "\n")
    log("plikow w paczce:", len(files))
    shutil.rmtree(os.path.join(ROOT, "build"), ignore_errors=True)


if __name__ == "__main__":
    main()
