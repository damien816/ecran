#!/usr/bin/env python3
"""Construit playlist.json à partir de content/ : alterne les slides sport et les pubs des marques.

  content/config.json   réglages généraux (player, couleurs, sportPerPub)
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

cfg = load("config.json", {})
S = live(load("sport.json", {"items": []})["items"])
P = live(load("pubs.json", {"items": []})["items"])
M = live(load("magasin.json", {"items": []})["items"])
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
(ROOT / "playlist.json").write_text(json.dumps(playlist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"playlist.json : {len(out)} éléments ({len(S)} sport, {len(P)} pubs, {len(M)} messages)")
