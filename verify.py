"""Weryfikacja paczki: skan sekretów, składnia skryptów, zgodność zip/tar, test prepare_sd."""
import os, re, sys, zipfile, tarfile, hashlib, subprocess, tempfile, shutil, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL = sys.argv[1] if len(sys.argv) > 1 else "y21ga"
zp = [x for x in glob.glob(os.path.join(ROOT, "dist", "yi-cam-%s-*.zip" % MODEL)) if "na-karte" not in x][0]
tp = glob.glob(os.path.join(ROOT, "dist", "yi-cam-%s-*.tar.gz" % MODEL))[0]
z = zipfile.ZipFile(zp)
t = tarfile.open(tp)
zn = sorted(n for n in z.namelist() if not n.endswith("/"))
tn = sorted(m.name for m in t.getmembers() if m.isfile())
print("zip:", len(zn), "tar:", len(tn), "te same nazwy:", zn == tn)
same = all(hashlib.sha256(z.read(n)).digest() == hashlib.sha256(t.extractfile(n).read()).digest() for n in zn)
print("identyczna zawartosc zip/tar:", same)

_sf = os.path.join(ROOT, ".secrets-scan.txt")   # prywatne wzorce (SSID, hasla) - poza repo
_priv = [l.strip().encode() for l in open(_sf, encoding="utf8")] if os.path.exists(_sf) else []
secrets = [x for x in _priv if x and not x.startswith(b"#")] + [b"mqttv4", b"proxychains4", b"wifi_psk="]
hits = []
for n in zn:
    d = z.read(n)
    for s in secrets:
        if s in d and not (s == b"wifi_psk=" and n == "Factory/configure_wifi.cfg.ori") and not (s == b"wifi_psk=" and n in ("Factory/configure_wifi.sh", "yi-cam/script/configure_wifi.sh")):
            hits.append((n, s.decode()))
print("trafienia sekretow/pozostalosci:", hits or "brak")
print("zakazane pliki:", [n for n in zn if re.search(r"(configure_wifi\.cfg$|\.bak|\.log$|swapfile|mtdblock|restore\.tar|dropbear_.*host_key)", n)] or "brak")

tmp = tempfile.mkdtemp()
z.extractall(tmp)
bad = []
sh = [os.path.join(dp, f) for dp, _, fs in os.walk(tmp) for f in fs if f.endswith(".sh") or f in ("cloudAPI",)]
for p in sh:
    r = subprocess.run(["sh", "-n", p], capture_output=True, text=True)
    if r.returncode:
        bad.append((os.path.relpath(p, tmp), r.stderr.strip()[:80]))
print("skryptow sh:", len(sh), "bledy skladni:", bad or "brak")
conf = open(os.path.join(tmp, "yi-cam/etc/system.conf")).read()
print("system.conf: PASSWORD puste:", "PASSWORD=\n" in conf, "| SSH puste:", "SSH_PASSWORD=\n" in conf, "| telnet:", re.search("TELNETD=(\\w+)", conf).group(1), "| ftp:", re.search("FTPD=(\\w+)", conf).group(1))
print("model/version:", open(os.path.join(tmp, "yi-cam/model_suffix")).read().strip(), open(os.path.join(tmp, "yi-cam/version")).read().strip())
print("Factory:", sorted(os.listdir(os.path.join(tmp, "Factory"))))

# test prepare_sd na pustym katalogu
card = tempfile.mkdtemp()
r = subprocess.run([sys.executable, os.path.join(ROOT, "prepare_sd.py"), "--sd", card, "--package", zp, "--wifi-ssid", "Siec Testowa", "--wifi-psk", "tajneHaslo1", "--yes"], capture_output=True, text=True)
print(r.stdout.strip()[-600:], r.stderr.strip()[-300:])
c2 = open(os.path.join(card, "yi-cam/etc/system.conf")).read()
pw = re.search(r"(?m)^PASSWORD=(.*)$", c2).group(1)
print("po prepare_sd: haslo dlugosc", len(pw), "SSH == PASSWORD:", re.search(r"(?m)^SSH_PASSWORD=(.*)$", c2).group(1) == pw)
print("cfg wifi:", open(os.path.join(card, "Factory/configure_wifi.cfg")).read().strip().replace("tajneHaslo1", "***"))
print("hostname:", open(os.path.join(card, "yi-cam/etc/hostname")).read().strip())
shutil.rmtree(tmp); shutil.rmtree(card)

# --- kontrola renamu yi-hack -> yi-cam: zadnych pozostalosci w nazwach i tresci (takze w gz/bz2) ---
import gzip, bz2
z2 = zipfile.ZipFile(zp)
left = []
pat = re.compile(rb"yi[-_ ]?hack", re.I)
for n in z2.namelist():
    if pat.search(n.encode()):
        left.append(("nazwa", n))
    d = z2.read(n)
    for dec in (lambda x: x, lambda x: gzip.decompress(x) if x[:2] == b"\x1f\x8b" else b"", lambda x: bz2.decompress(x) if x[:3] == b"BZh" else b""):
        try:
            dd = dec(d)
        except Exception:
            dd = b""
        for m in pat.finditer(dd):
            left.append((n, dd[max(0, m.start() - 20):m.end() + 20]))
print("pozostalosci yi-hack:", left or "brak")
print("katalogi w korzeniu:", sorted({n.split("/")[0] for n in z2.namelist()}))
