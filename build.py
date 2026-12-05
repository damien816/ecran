#!/usr/bin/env python3
"""Construit playlist.json à partir de content/ : alterne les slides sport et les pubs des marques.

  content/config.json   réglages généraux (player, couleurs, sportPerPub, hours)
  content/sport.json    slides de résultats et de programme (réécrit chaque matin par la tâche planifiée)
  content/pubs.json     films des marques (Nike, adidas, Puma...)
  content/magasin.json  messages du magasin (enabled:false pour les couper)

Usage : python3 build.py   (puis commit + push de playlist.json et content/)
"""
import json, math, datetime, pathlib
try:
    from zoneinfo import ZoneInfo
    NOW = datetime.datetime.now(ZoneInfo("Europe/Paris"))
except Exception:
    NOW = datetime.datetime.now()

ROOT = pathlib.Path(__file__).resolve().parent
C = ROOT / "content"

def load(name, default):
    p = C / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default

def live(items):
    """Garde les éléments activés et non expirés (le lecteur refiltre les dates à l'affichage)."""
    today = NOW.strftime("%Y-%m-%d")
    return [i for i in items if i.get("enabled", True) and not (i.get("to") and i["to"] < today)]

def avc_codec(src):
    # chaîne de codec pour Media Source (lue dans la boîte avcC du MP4)
    f = ROOT / src
    if not f.exists():
        return None
    b = f.read_bytes()[:300000]
    i = b.find(b"avcC")
    return "avc1.%02x%02x%02x" % (b[i + 5], b[i + 6], b[i + 7]) if i > 0 else None

cfg = load("config.json", {})
S = live(load("sport.json", {"items": []})["items"])
P = live(load("pubs.json", {"items": []})["items"])
M = live(load("magasin.json", {"items": []})["items"])
for it in S + P + M:
    if it.get("type") == "video" and it.get("src") and not it.get("codec"):
        c = avc_codec(it["src"])
        if c:
            it["codec"] = c
k = max(1, int(cfg.get("sportPerPub", 2)))

seq = []
if S:
    blocks = max(math.ceil(len(S) / k), len(P), 1)
    for b in range(blocks):
        for j in range(k):
            seq.append(S[(b * k + j) % len(S)])
        if P:
            seq.append(P[b % len(P)])
        if M and b % 3 == 2:
            seq.append(M[(b // 3) % len(M)])
else:
    seq = P + M
if not seq:
    seq = [{"type": "ambiance", "title": "Bienvenue", "text": "Intersport Mont-Saint-Martin", "duration": 20}]

# dédoublonnage des enchaînements identiques consécutifs (petites listes)
out = [x for i, x in enumerate(seq) if i == 0 or x is not seq[i - 1]]

playlist = {
    "version": NOW.strftime("%Y-%m-%d %H:%M"),
    "player": cfg.get("player", "1.0"),
    "updateEveryMinutes": cfg.get("updateEveryMinutes", 3),
    "defaultDuration": cfg.get("defaultDuration", 12),
    "colors": cfg.get("colors", {}),
    "debug": bool(cfg.get("debug", False)),
    "items": out,
}
if cfg.get("hours"):
    playlist["hours"] = cfg["hours"]  # écran noir en dehors de ces heures (heure de Paris)
(ROOT / "playlist.json").write_text(json.dumps(playlist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"playlist.json : {len(out)} éléments ({len(S)} sport, {len(P)} pubs, {len(M)} messages)")


# ======================================================================
# Écran du rayon cycle (2e écran, depuis le 05/12/2026) : https://damien816.github.io/ecran/velo/
#   content/velo/config.json   réglages (player, couleurs, horaires, infoPerVideo)
#   content/velo/rando.json    agenda des randos VTT (lignes datées : elles disparaissent seules après leur date)
#   content/velo/atelier.json  atelier cycles et tarifs (tarifs transmis par Eugenia)
#   content/velo/nakamura.json marque Nakamura et promotions (promo = validée par Damien, from/to obligatoires)
#   content/velo/videos.json   films Nakamura (fichiers dans media/, chemin "../media/…")
# velo/index.html est une copie du lecteur index.html (polices en ../fonts/) : ne jamais le modifier à la main.
# ======================================================================
VC = C / "velo"
if VC.exists():
    vcfg = json.loads((VC / "config.json").read_text(encoding="utf-8"))
    def vload(name):
        p = VC / name
        return live(json.loads(p.read_text(encoding="utf-8"))["items"]) if p.exists() else []
    groups = [vload(n) for n in ("rando.json", "nakamura.json", "atelier.json")]
    groups = [g for g in groups if g]
    vids = vload("videos.json")
    for it in vids:
        if it.get("type") == "video" and it.get("src") and not it.get("codec"):
            c = avc_codec(it["src"].replace("../", "", 1))
            if c:
                it["codec"] = c
    # tourniquet : une slide de chaque groupe à tour de rôle, une vidéo toutes les infoPerVideo slides
    info, idx = [], [0] * len(groups)
    total = sum(len(g) for g in groups)
    while len(info) < total and groups:
        for gi, g in enumerate(groups):
            if idx[gi] < len(g):
                info.append(g[idx[gi]]); idx[gi] += 1
    k2 = max(1, int(vcfg.get("infoPerVideo", 3)))
    vseq = []
    if vids:
        nblocks = max(math.ceil(len(info) / k2), len(vids))
        for b in range(nblocks):
            vseq.extend(info[b * k2:(b + 1) * k2] if b * k2 < len(info) else info[(b * k2) % max(len(info), 1):][:k2])
            vseq.append(vids[b % len(vids)])
    else:
        vseq = info
    if not vseq:
        vseq = [{"type": "ambiance", "title": "Rayon cycles", "text": "Intersport Mont-Saint-Martin", "duration": 20}]
    vpl = {
        "version": NOW.strftime("%Y-%m-%d %H:%M"),
        "player": vcfg.get("player", "1.5"),
        "updateEveryMinutes": vcfg.get("updateEveryMinutes", 3),
        "defaultDuration": vcfg.get("defaultDuration", 14),
        "colors": vcfg.get("colors", {}),
        "debug": bool(vcfg.get("debug", False)),
        "items": vseq,
    }
    if vcfg.get("hours"):
        vpl["hours"] = vcfg["hours"]
    (ROOT / "velo").mkdir(exist_ok=True)
    (ROOT / "velo" / "playlist.json").write_text(json.dumps(vpl, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    page = page.replace("url(fonts/", "url(../fonts/").replace("<title>Écran magasin</title>", "<title>Écran rayon cycle</title>")
    (ROOT / "velo" / "index.html").write_text(page, encoding="utf-8")
    print(f"velo/playlist.json : {len(vseq)} éléments ({len(info)} infos, {len(vids)} vidéos)")
