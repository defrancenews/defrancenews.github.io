# Construit carousel.json à partir de la réponse JSON du module IA de Make.
import base64, json, os, sys
ai = json.loads(base64.b64decode(os.environ["AI_B64"]).decode("utf-8"))
lang = os.environ.get("LANG_MAIN", "fr")
theme = os.environ.get("THEME", "").strip()
de = lang == "de"
def g(k): return (ai.get(k) or "").strip()
def pair(k):  # (principal, secondaire)
    return (g(k + "_de"), g(k + "_fr")) if de else (g(k + "_fr"), g(k + "_de"))
photo_url, _, author = g("image").partition("|")
author = author.replace(" / Unsplash", "").strip()
credit_full = os.environ.get("IMG_CREDIT", "").strip()  # ex. "Nom / Unsplash" ou "Nom / Wikimedia Commons (CC BY-SA)"
if os.environ.get("IMG_URL", "").strip():
    photo_url = os.environ["IMG_URL"].strip()
t1, t2 = pair("titre"); q1, q2 = pair("quoi"); c1, c2 = pair("chiffre"); e1, e2 = pair("enjeu"); s1, s2 = pair("suite")
tags = ["Informer, inspirer, rapprocher.", "Informieren, inspirieren, verbinden."]
RUB_DE = {"Défense": "Verteidigung", "Politique": "Politik", "Économie": "Wirtschaft", "Énergie": "Energie",
          "Spatial": "Raumfahrt", "Géopolitique": "Geopolitik", "Entreprises": "Unternehmen", "Retail": "Handel",
          "Tech": "Tech", "Industrie": "Industrie"}
media = g("media")
if not media or "defrance" in media.lower():  # le média source, jamais DeFrance lui-même
    media = g("sources").split(",")[0].split("/")[0].strip()
KICK = {
  "ville":   (("Die Geschichte · L’histoire", "L’histoire · Die Geschichte"), ("Warum es zählt · Pourquoi ça compte", "Pourquoi ça compte · Warum es zählt")),
  "culture": (("Zu entdecken · À découvrir", "À découvrir · Zu entdecken"), ("Warum es zählt · Pourquoi ça compte", "Pourquoi ça compte · Warum es zählt")),
}
_kq, _ke = KICK.get(theme, (("Worum es geht · Ce qui se passe", "Ce qui se passe · Worum es geht"), ("Was auf dem Spiel steht · L’enjeu", "L’enjeu · Was auf dem Spiel steht")))
KQ = _kq[0] if de else _kq[1]; KE = _ke[0] if de else _ke[1]
RUBRIC = {"ville": ("Städte", "Villes"), "culture": ("Kultur", "Culture")}.get(theme)
RUBRIC = (RUBRIC[0] if de else RUBRIC[1]) if RUBRIC else ((RUB_DE.get(g("rubrique"), g("rubrique")) if de else g("rubrique")) or "Actu")
cfg = {
  "id": os.environ["CID"], "photo": "photo.jpg", "photo_url": photo_url.strip(),
  "rubric": RUBRIC, "theme": theme,
  "credit": ("Foto: " if de else "Photo : ") + (credit_full or (author + " / Unsplash")),
  "sources": ("Quellen / Sources : " if de else "Sources / Quellen : ") + g("sources"),
  "slides": [
    {"type": "cover", "title": t1, "sub_de": t2},
    {"type": "split", "kicker": KQ, "fr": q1, "de": q2},
    {"type": "number", "big": g("chiffre"), "fr": c1, "de": c2},
    {"type": "quote", "kicker": KE, "fr": e1, "de": e2,
     "by": ("Laut " if de else "D’après ") + media},
    {"type": "end", "kicker": (("MERKEN   ·   À RETENIR" if de else "À RETENIR   ·   MERKEN") if g("fin") == "retenir"
                               else ("AUSBLICK   ·   À SUIVRE" if de else "À SUIVRE   ·   AUSBLICK")), "big": g("date_suite"), "fr": s1, "de": s2,
     "tags": tags[::-1] if de else tags},
  ]}
json.dump(cfg, open("in/carousel.json", "w"), ensure_ascii=False)
print(json.dumps(cfg, ensure_ascii=False)[:300])
