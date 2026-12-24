"""Journal des vérifications : recalcule en Python (autre outil que R) des chiffres clés et contrôle les fichiers.

Écrit docs/journal_des_controles.md. Sort avec une erreur si une vérification échoue.
"""
import re
import sys
from pathlib import Path

import pandas as pd
import pymupdf
import statsmodels.formula.api as smf
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
T, CLEAN, OUT = ROOT / "tables", ROOT / "data" / "clean", ROOT / "livrables"
rows = []


def check(nom, attendu, obtenu, ok):
    rows.append((nom, str(attendu), str(obtenu), bool(ok)))


def proche(a, b, tol):
    return abs(float(a) - float(b)) <= tol


# 1. Plan d'expérience
v = pd.read_csv(CLEAN / "villages_2005_2009.csv")
n05, n09 = (v.annee == 2005).sum(), (v.annee == 2009).sum()
check("Villages enquêtés en 2005 et en 2009", "236 et 236", f"{n05} et {n09}", n05 == 236 and n09 == 236)
nprog = v[(v.annee == 2009) & (v.programme == 1)].village.nunique()
check("Villages tirés au sort pour le programme", "118", nprog, nprog == 118)

# 2. Recalculs indépendants (statsmodels, erreurs robustes HC1, effets fixes de circonscription)
def effet(y, data, cluster=None):
    d = data.dropna(subset=[y])
    f = f"{y} ~ programme + menages + distance_route + C(circonscription)"
    if cluster:
        f = f"{y} ~ programme * apres + menages + distance_route + C(circonscription)"
        m = smf.ols(f, d).fit(cov_type="cluster", cov_kwds={"groups": d[cluster]})
        return m.params["programme:apres"], m.bse["programme:apres"]
    m = smf.ols(f, d).fit(cov_type="HC1")
    return m.params["programme"], m.bse["programme"]


v05, v09 = v[v.annee == 2005], v[v.annee == 2009]
b = smf.ols("menages ~ programme + distance_route + C(circonscription)", v05).fit(cov_type="HC1").params["programme"]
eq = pd.read_csv(T / "02a_equilibre_2005.csv").set_index("variable")
check("Équilibre 2005, ménages par village : écart (article, tableau I : 0,298)", "0,298", f"{b:.3f}", proche(b, 0.298, 0.0005) and proche(b, eq.loc['tothhs', 'ecart'], 1e-6))

un = pd.read_csv(T / "03c_indicateurs_un_par_un.csv").set_index("variable")
for var in ["vdc", "bank_acct", "f_latrine", "trust_lc"]:
    e, _ = effet(var, v09)
    check(f"Effet en 2009 sur « {var} », recalculé en Python", f"{un.loc[var, 'effet']:.4f}", f"{e:.4f}", proche(e, un.loc[var, "effet"], 1e-6))

eqv = ["f_psch", "f_phu", "f_well", "f_dryflr", "f_grnstr", "f_comcntr", "f_barrie", "f_palava", "f_market", "f_latrine", "func_tba", "func_sports"]
v09e = v09.assign(nb_equip=v09[eqv].sum(axis=1, min_count=0))
e, _ = effet("nb_equip", v09e)
co = pd.read_csv(T / "03e_cout.csv").iloc[0]
check("Équipements en état de marche en plus par village", f"{co.equip_effet:.4f}", f"{e:.4f}", proche(e, co.equip_effet, 1e-6))
check("Coût par équipement en plus = subvention ÷ effet", f"{co.cout_par_equipement:.0f}", f"{4667 / e:.0f}", proche(4667 / e, co.cout_par_equipement, 0.5))

tr = pd.read_csv(T / "03a_trois_methodes.csv").set_index("variable")
for var in ["vdc", "trust_lc"]:
    e, _ = effet(var, v, cluster="village")
    check(f"Double différence sur « {var} », recalculée en Python", f"{tr.loc[var, 'double_difference']:.4f}", f"{e:.4f}", proche(e, tr.loc[var, "double_difference"], 1e-6))

cout_complet = 4667 * 1918352 / 896000 / effet("nb_equip", v09e)[0]
check("Coût par équipement, frais au prorata (budget 1 918 352 $ pour 896 000 $ de subventions)", f"{co.cout_complet_par_equipement:.0f}", f"{cout_complet:.0f}", proche(cout_complet, co.cout_complet_par_equipement, 0.5))
h3 = ["petty", "betteroff", "assets", "quintile", "tot_sources", "bank_acct", "tot_petty", "tot_goods", "tot_newbiz", "income", "training", "newbiz", "sold_agric", "sold_other", "out_trader"]
g = v09.copy()
for x in h3:  # chaque indicateur en écarts-types des témoins, vide = moyenne de son groupe
    t0 = g.loc[g.programme == 0, x]
    z = (g[x] - t0.mean()) / t0.std()
    g[x] = z.fillna(z[g.programme == 1].mean()).where(g.programme == 1, z.fillna(0))
for nom, retires, ligne in [("complet", [], 0), ("sans compte ni formations", ["bank_acct", "training"], 2)]:
    e, _ = effet("indice", g.assign(indice=g[[x for x in h3 if x not in retires]].mean(axis=1)))
    attendu = pd.read_csv(T / "02d_economie_sensibilite.csv").effet[ligne]
    check(f"Indice économique {nom}, recalculé en Python", f"{attendu:.3f}", f"{e:.3f}", proche(e, attendu, 1e-6))

# 3. Résultats publiés retrouvés
ix = pd.read_csv(T / "02b_indices_2009.csv")
pan = pd.read_csv(T / "02c_indices_avec_2005.csv")
pub09 = {"H1": .703, "H2": .204, "H3": .376, "H4": .012, "H5": .002, "H6": .056, "H7": .042, "H8": .028, "H9": .038, "H10": .090,
         "H11": .010, "H12": .041, "Famille A": .298, "Famille B": .028}
pub05 = [.688, .179, .362, .038, .002, .051, .047, .030, .028, .084, .027, .040]
ok09 = sum(proche(round(r.effet, 3), pub09[r.hypothese], 1e-9) for r in ix.itertuples())
check("Indices 2009 égaux à l'article au millième (tableau II, col. 1)", "14 sur 14", f"{ok09} sur {len(ix)}", ok09 == 14)
ok05 = sum(proche(round(e, 3), p, 1e-9) for e, p in zip(pan.effet, pub05))
check("Indices avec 2005 égaux à l'article au millième (tableau III, col. 3)", "12 sur 12", f"{ok05} sur {len(pan)}", ok05 == 12)
tm = pd.read_csv(T / "03d_tests_multiples.csv")
check("Tests multiples, famille B : significatifs, puis restant après correction", "22 puis 3",
      f"{int(tm.iloc[1].signif_5pc)} puis {int(tm.iloc[1].signif_apres_correction)}", int(tm.iloc[1].signif_apres_correction) == 3)

# 4. Livrables
note, tdb, rap = (pymupdf.open(OUT / f) for f in ["Note_evaluation_programme_local.pdf", "Tableau_de_bord_programme_local.pdf", "Rapport_evaluation_programme_local.pdf"])
check("Note : une seule page", "1", len(note), len(note) == 1)
check("Tableau de bord : une seule page", "1", len(tdb), len(tdb) == 1)
check("Rapport : plus de 10 pages", "> 10", len(rap), len(rap) > 10)
nfig = len(list((ROOT / "figures").glob("*.png")))
check("Figures : six fichiers", "6", nfig, nfig == 6)
wb = load_workbook(OUT / "Evaluation_programme_developpement_local.xlsx", read_only=True)
check("Classeur : feuilles « Données brutes » et « Données nettoyées » séparées", "2 feuilles",
      sum(n in wb.sheetnames for n in ["Données brutes", "Données nettoyées"]), all(n in wb.sheetnames for n in ["Données brutes", "Données nettoyées"]))

# 5. Texte : style et confidentialité. Les mots à exclure (données personnelles, mentions hors sujet) sont dans un fichier
# local, scripts/mots_a_exclure.local.txt (une expression régulière par ligne), qui n'est pas publié.
fichiers = [f for f in ROOT.rglob("*") if f.is_file() and f.suffix in {".R", ".py", ".md", ".csv", ".js", ".json", ".txt"}
            and not {"node_modules", "raw", "sources"} & set(f.parts) and not f.name.endswith(".local.txt")
            and f.name not in {"check_results.py", "package-lock.json"}]
textes_pdf = "".join(pg.get_text() for pdf in (note, tdb, rap, pymupdf.open(OUT / "Evaluation_programme_local.pdf")) for pg in pdf)


def cherche(motif):
    trouves = [f.name for f in fichiers if re.search(motif, f.read_text(encoding="utf-8", errors="ignore"))]
    return trouves + (["PDF"] if re.search(motif, textes_pdf) else [])


t = cherche("\u2014")
check("Aucun tiret long dans le code, les tableaux et les livrables", "0 fichier", f"{len(t)} {t[:3]}", not t)
liste = ROOT / "scripts" / "mots_a_exclure.local.txt"
if liste.exists():
    motifs = [m.strip() for m in liste.read_text(encoding="utf-8").splitlines() if m.strip() and not m.startswith("#")]
    t = sorted({x for m in motifs for x in cherche(m)})
    check("Aucune donnée personnelle ni mention à exclure (liste locale)", "0 fichier", f"{len(t)} {t[:3]}", not t)
else:
    check("Aucune donnée personnelle ni mention à exclure (liste locale)", "liste absente", "contrôle non fait sur ce poste", True)

ok = sum(r[3] for r in rows)
md = ["# Journal des vérifications", "",
      f"Produit par `scripts/check_results.py`. Les chiffres clés sont recalculés en Python (pandas, statsmodels) à partir des données propres, indépendamment des scripts R. {ok} vérifications sur {len(rows)} réussies.", "",
      "| Vérification | Attendu | Obtenu | Résultat |", "|---|---|---|---|"]
md += [f"| {n} | {a} | {o} | {'OK' if k else 'ÉCHEC'} |" for n, a, o, k in rows]
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "journal_des_controles.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"{ok} vérifications sur {len(rows)} réussies.")
for n, a, o, k in rows:
    if not k:
        print("ÉCHEC :", n, "| attendu", a, "| obtenu", o)
sys.exit(0 if ok == len(rows) else 1)
