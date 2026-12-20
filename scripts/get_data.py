"""Télécharge les données de l'évaluation depuis le 3ie Dataverse (doi:10.7910/DVN/QXEZBN).

Le Dataverse demande un court formulaire (nom, adresse, organisation, usage) avant le téléchargement,
et l'acceptation de son accord d'utilisation (licence CC BY-NC-SA 4.0, interdiction d'identifier des personnes).
Les réponses se donnent par variables d'environnement, jamais écrites dans le code :

    DATAVERSE_NOM, DATAVERSE_EMAIL, DATAVERSE_ORGANISATION (facultatif), DATAVERSE_FONCTION (facultatif)

Si data/raw/gobifo.zip existe déjà, rien n'est téléchargé : on vérifie seulement le contenu et on décompresse.
"""
import hashlib
import json
import os
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
ZIP = RAW / "gobifo.zip"
DOI = "doi:10.7910/DVN/QXEZBN"
URL = f"https://dataverse.harvard.edu/api/access/dataset/:persistentId/?persistentId={DOI}&format=original"
QUESTION_USAGE = 44  # identifiant de la question « usage prévu » du formulaire 3ie


def telecharger():
    nom, email = os.environ.get("DATAVERSE_NOM"), os.environ.get("DATAVERSE_EMAIL")
    if not (nom and email):
        raise SystemExit("Renseigner DATAVERSE_NOM et DATAVERSE_EMAIL (formulaire demandé par le Dataverse), "
                         "ou déposer le fichier téléchargé à la main dans data/raw/gobifo.zip.")
    corps = {"guestbookResponse": {"name": nom, "email": email,
                                   "institution": os.environ.get("DATAVERSE_ORGANISATION", "Independent"),
                                   "position": os.environ.get("DATAVERSE_FONCTION", "Statistician-Economist"),
                                   "answers": [{"id": QUESTION_USAGE, "value": "Reproduction of the original analysis"}]}}
    req = urllib.request.Request(URL, data=json.dumps(corps).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        lien = json.load(r)["data"]["signedUrl"]
    RAW.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(lien, timeout=600) as r, open(ZIP, "wb") as f:
        f.write(r.read())


if not ZIP.exists():
    telecharger()
with zipfile.ZipFile(ZIP) as z:
    z.extractall(RAW)
interne = RAW / "replication" / "Replication Files.zip"
with zipfile.ZipFile(interne) as z:
    z.extractall(RAW / "replication")
attendu = RAW / "replication" / "Replication Files" / "gbf_analysis.dta"
if not attendu.exists():
    sys.exit("Fichier attendu absent : " + str(attendu))
empreinte = hashlib.sha256(attendu.read_bytes()).hexdigest()
(RAW / "EMPREINTE.txt").write_text(f"gbf_analysis.dta  sha256 {empreinte}\n", encoding="utf-8")
print("Données prêtes :", attendu.relative_to(ROOT), "| sha256", empreinte[:16])
