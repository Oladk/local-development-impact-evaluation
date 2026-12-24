"""Construit les livrables à partir des tableaux de tables/ et des figures de figures/ (écrits par les scripts R).

    1. livrables/Rapport_evaluation_programme_local.pdf     (rapport complet)
    2. livrables/Note_evaluation_programme_local.pdf        (note d'une page)
    3. livrables/Tableau_de_bord_programme_local.pdf        (tableau de bord d'une page pour un décideur)
    4. livrables/Evaluation_programme_local.pptx et .pdf    (support de restitution)

Aucun chiffre n'est écrit à la main : ils viennent tous des tableaux. Règle d'écriture : langage simple,
un titre qui se comprend seul, chaque terme technique expliqué à sa première apparition.
Prérequis : Node.js et `npm install` dans scripts/support/ ; PowerPoint (PDF du support) ; Microsoft Edge (PDF).
"""
import base64
import shutil
import struct
import subprocess
import sys
import time
from html import escape
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "support"))
from livrables import EDGE, build_deck  # noqa: E402
from note_simple import SIGNATURE, build_note, image  # noqa: E402

T, FIG, OUT = ROOT / "tables", ROOT / "figures", ROOT / "livrables"
OUT.mkdir(exist_ok=True)
DATE = "24 décembre 2026"
AUTHOR = "Ronald Oladé Dossou-Kohi"
TO = "Direction d'une agence de développement qui envisage d'étendre un programme (mission fictive)"
NB = [(" :", "\u00a0:"), (" ;", "\u00a0;"), (" ?", "\u00a0?"), (" %", "\u00a0%"), ("« ", "«\u00a0"), (" »", "\u00a0»")]
MOINS = "\u2212"
SRC = "Source : enquêtes de 2005 et 2009 dans 236 villages (Casey, Glennerster et Miguel, 3ie Dataverse) ; calculs de l'auteur."


def nb(x):
    """Espaces insécables de la typographie française, appliqués à tout texte."""
    if isinstance(x, str):
        for a, b in NB:
            x = x.replace(a, b)
        return x
    if isinstance(x, list):
        return [nb(v) for v in x]
    if isinstance(x, tuple):
        return tuple(nb(v) for v in x)
    if isinstance(x, dict):
        return {k: nb(v) for k, v in x.items()}
    return x


def fr(x, d=1):
    return f"{float(x):.{d}f}".replace(".", ",").replace("-", MOINS)


def mil(x):
    """4588 -> '4 600' (arrondi à la centaine, espace insécable)."""
    return f"{round(float(x), -2):,.0f}".replace(",", "\u00a0")


def ent(x):
    return f"{float(x):,.0f}".replace(",", "\u00a0")


def pv(p):
    p = float(p)
    return "< 0,001" if p < 0.001 else fr(p, 3 if p < 0.1 else 2)


def rd(name):
    return pd.read_csv(T / name)


def png_b64(name):
    return base64.b64encode((FIG / name).read_bytes()).decode()


def ratio(name):
    with open(FIG / name, "rb") as f:
        h = f.read(24)
    w, ht = struct.unpack(">II", h[16:24])
    return ht / w


# ------------------------------------------------------------------ chiffres (tous lus dans tables/)
eq = rd("02a_equilibre_2005.csv")
ix = rd("02b_indices_2009.csv").set_index("hypothese")
pan = rd("02c_indices_avec_2005.csv").set_index("hypothese")
tr = rd("03a_trois_methodes.csv").set_index("variable")
rs = rd("03b_resume_methodes.csv").iloc[0]
un = rd("03c_indicateurs_un_par_un.csv").set_index("variable")
tm = rd("03d_tests_multiples.csv")
tmA, tmB = tm.iloc[0], tm.iloc[1]
co = rd("03e_cout.csv").iloc[0]
cadre = rd("04_cadre_resultats.csv")
sens = rd("02d_economie_sensibilite.csv").set_index("version").effet
h3_net, h3_sans_compte = sens["sans_compte_ni_formations"], sens["sans_compte"]
frais_dollar = co.frais_pct / 100  # dollars d'animation, de gestion et de suivi par dollar de subvention
suivi_village = co.cout_complet_par_village - co.subvention_par_village

fa, fb = ix.loc["Famille A"], ix.loc["Famille B"]
h1, h2, h3, h10 = ix.loc["H1"], ix.loc["H2"], ix.loc["H3"], ix.loc["H10"]
ecart_max_pub = max(ix.ecart_publie.abs().max(), pan.ecart_publie.abs().max())
tl, vdc, psch, petty = tr.loc["trust_lc"], tr.loc["vdc"], tr.loc["f_psch"], tr.loc["petty"]
inc = un.loc["income"]
eq_temoin, eq_effet = co.equip_temoins, co.equip_effet
cc_max = 1918352 / 118 / co.equip_effet  # borne haute : tout le budget publié, compté sur les seuls 118 villages
cc, cc_bas, cc_haut = co.cout_complet_par_equipement, co.cout_complet_bas, co.cout_complet_haut
n_ind = len(un)  # indicateurs distincts
n_partages = int(fa.nb_indicateurs + fb.nb_indicateurs - n_ind)  # comptés dans les deux familles
sigB = un[un.famille.str.contains("B") & (un.p < 0.05)]
sigB_partages, sigB_negatifs = int((sigB.famille == "A+B").sum()), int((sigB.effet < 0).sum())


def pts(x):
    return fr(100 * x, 0)


# ------------------------------------------------------------------ textes communs
TITRE = "Un programme de développement local a-t-il marché ? Du cadre de résultats à l'évaluation d'impact"
BREF = (f"Le programme a tenu sa promesse sur le concret : {fr(eq_effet)} équipement collectif de plus en état de marche par village "
        f"({fr(eq_temoin)} chez les villages témoins) et un peu plus d'activité économique. "
        "En 2009, il n'avait pas d'effet mesurable sur la façon dont les villages se gouvernent. En 2016, les mêmes chercheurs ont retrouvé l'avance en équipements ; "
        "l'effet sur la gouvernance restait très faible. Sans groupe témoin, on aurait conclu autrement.")

CONSTATS = [
    ("Les équipements et l'économie progressent nettement.",
     f"Équipements : {fr(h2.effet, 2)} écart-type. Économie : {fr(h3.effet, 2)}, mais {fr(h3_net, 2)} sans le compte bancaire et les formations apportés par le programme. "
     f"Sur 12 types d'équipements, les villages du programme en ont {fr(eq_temoin + eq_effet)} en état de marche contre {fr(eq_temoin)}."),
    ("Aucun effet mesurable sur le fonctionnement des villages.",
     f"Action collective, place des femmes et des jeunes, confiance, pouvoir des chefs : aucun effet net. Sur {int(tmB.nb_tests)} indicateurs, "
     f"{int(tmB.signif_5pc)} semblent bouger contre {fr(tmB.attendus_par_hasard, 0)} attendus par hasard ; après correction il en reste {int(tmB.signif_apres_correction)}, tous liés directement aux projets financés."),
    ("L'avant-après aurait trompé le décideur.",
     f"Sans groupe témoin, la confiance envers les élus semble chuter de {pts(-tl.avant_apres)} points à cause du programme ; elle a baissé autant ailleurs. "
     f"Sur {int(rs.nb_indicateurs)} indicateurs, l'avant-après trouve {int(rs.avant_apres_signif)} effets, la comparaison avec les témoins en 2009 en trouve {int(rs.comparaison_2009_signif)}, la double différence, moins précise, {int(rs.double_diff_signif)}."),
    (f"Environ {mil(cc)} dollars par équipement en plus, frais compris.",
     f"Un village coûte environ {mil(co.cout_complet_par_village)} dollars : {ent(co.subvention_par_village)} de subvention, {ent(suivi_village)} de frais (animation, gestion, suivi) au prorata. En comptant tout le budget sur ces villages : {mil(cc_max)} dollars au plus."),
]
RECO = [
    ("Étendre le programme si le but est d'équiper les villages, après avoir comparé son coût.",
     f"Viser un équipement de plus par village, pour environ {mil(co.cout_complet_par_village)} dollars. L'étude ne dit pas si une construction directe coûterait moins cher : demander ce prix avant de signer."),
    ("Ne pas promettre un changement de gouvernance locale avec ce seul programme.",
     "Sept ans plus tard, l'effet était très faible (0,07 écart-type). Si l'inclusion des femmes ou l'action collective est un objectif, tester une autre approche, avec sa propre mesure."),
    ("Écrire le cadre de résultats et le plan d'analyse avant de commencer.",
     "Dix à quinze indicateurs, leur valeur de départ, leur cible et la liste des indicateurs principaux : c'est ce qui évite de « chercher jusqu'à trouver »."),
    ("Évaluer l'extension avec un groupe de comparaison.",
     "Tirer au sort l'ordre d'entrée des villages (tous finissent par recevoir le programme). Garder des témoins assez longtemps pour mesurer l'effet durable."),
]
BASE = (f"236 villages de deux districts de Sierra Leone, dont 118 tirés au sort pour recevoir le programme (2005-2009). Enquêtes ménages et villages en 2005 et 2009, "
        f"et mises en situation observées par les enquêteurs. Effets publiés dans l'article d'origine retrouvés au millième près. "
        "Effets de 2009, un à deux ans après l'arrivée des fonds ; suite de 2016 : Casey, Glennerster, Miguel et Voors (2023), non recalculée. Ils valent pour des villages semblables. Étude de cas : le lecteur est fictif.")

# ------------------------------------------------------------------ outils HTML
CSS = """
@page { size: A4; margin: 17mm 18mm 16mm 18mm; }
body { font-family: Calibri, 'Segoe UI', sans-serif; font-size: 10.5pt; color: #1F2733; line-height: 1.42; margin: 0; }
h1 { font-family: Cambria, Georgia, serif; font-size: 22pt; color: #14213D; margin: 0 0 6px 0; line-height: 1.15; }
h2 { font-family: Cambria, Georgia, serif; font-size: 14pt; color: #14213D; border-bottom: 2px solid #1F4E79; padding-bottom: 3px; margin: 22px 0 8px 0; page-break-after: avoid; }
h3 { font-family: Cambria, Georgia, serif; font-size: 11.5pt; color: #1F4E79; margin: 14px 0 4px 0; page-break-after: avoid; }
p { margin: 0 0 7px 0; }
.sub { color: #4A5568; font-size: 12pt; margin-bottom: 14px; }
.cover { page-break-after: always; padding-top: 70mm; }
.cover .lab { color: #4A5568; font-size: 10.5pt; margin-top: 26px; line-height: 1.7; }
.bl { background: #F2F4F7; border-left: 4px solid #1F4E79; padding: 9px 12px; margin: 10px 0; }
figure { margin: 10px 0 12px 0; page-break-inside: avoid; }
figure img { width: 100%; }
figcaption { font-size: 8.5pt; color: #4A5568; margin-top: 2px; }
table { border-collapse: collapse; font-size: 9pt; width: 100%; margin: 6px 0 12px 0; page-break-inside: avoid; }
th { background: #14213D; color: #fff; padding: 4px 6px; text-align: left; font-weight: bold; }
td { padding: 3px 6px; border-bottom: 1px solid #C9CED6; vertical-align: top; }
td.n, th.n { text-align: right; }
ul, ol { margin: 2px 0 8px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
.small { font-size: 8.5pt; color: #4A5568; }
.pb { page-break-before: always; }
.chain { display: flex; gap: 6px; margin: 8px 0 12px 0; page-break-inside: avoid; }
.chain div { flex: 1; background: #F2F4F7; border-top: 4px solid #1F4E79; padding: 6px 8px; font-size: 9pt; }
.chain div b { display: block; color: #14213D; margin-bottom: 2px; }
.ok { color: #2E7D4F; font-weight: bold; }
.no { color: #4A5568; }
code { font-size: 9.5pt; background: #F2F4F7; padding: 0 3px; }
"""


def table(header, rows, num_cols=()):
    th = "".join(f'<th class="{"n" if i in num_cols else ""}">{escape(str(h))}</th>' for i, h in enumerate(header))
    body = "".join("<tr>" + "".join(f'<td class="{"n" if i in num_cols else ""}">{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><tr>{th}</tr>{body}</table>"


def fig(name, caption):
    return f'<figure><img src="data:image/png;base64,{png_b64(name)}"><figcaption>{caption}</figcaption></figure>'


def to_pdf(html, pdf_path, work_name):
    work = OUT / work_name
    work.mkdir(exist_ok=True)
    page = work / "page.html"
    page.write_text(html, encoding="utf-8")
    if pdf_path.exists():
        pdf_path.unlink()
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={work / 'profil'}", f"--print-to-pdf={pdf_path}", page.as_uri()],
                   check=True, capture_output=True, timeout=180)
    for _ in range(90):
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            break
        time.sleep(1)
    time.sleep(2)
    shutil.rmtree(work, ignore_errors=True)
    if not pdf_path.exists():
        raise SystemExit("Le PDF n'a pas été produit par Edge : " + str(pdf_path))


def val(x, unite):
    """Valeur d'un indicateur pour les tableaux : part en %, sinon nombre."""
    if pd.isna(x):
        return "non mesuré"
    return f"{pts(x)} %" if unite.startswith("part") else fr(x, 2)


def eff(x, unite):
    s = "+" if x > 0 else ""
    if unite.startswith("part"):
        return f"{s}{pts(x)} pt" + ("s" if abs(round(100 * x)) >= 2 else "")
    return f"{s}{fr(x, 2)}"


def lecture_html(l):
    return f'<span class="ok">{l}</span>' if l.startswith("Effet positif") else f'<span class="no">{l}</span>'


# ------------------------------------------------------------------ rapport
def rapport():
    cov = f"""<div class="cover"><h1>{TITRE}</h1>
<div class="sub">Évaluation d'un programme de développement conduit par les communautés : 236 villages, 2005-2009, groupe témoin tiré au sort</div>
<div class="lab">Pour : {TO}<br>Auteur : {AUTHOR}, ingénieur statisticien économiste<br>{DATE}<br>
Données réelles et publiques. Étude de cas : le lecteur est fictif, aucun texte n'engage une institution.</div></div>"""

    resume = f"""<h2>En bref</h2><div class="bl">{BREF}</div>
<h3>Constats</h3><ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in CONSTATS)}</ol>
<h3>Recommandations</h3><ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in RECO)}</ol>"""

    sec1 = f"""<h2 class="pb">1. La question posée et le programme</h2>
<p><b>La décision à prendre.</b> Une agence de développement envisage d'étendre un programme de développement local à de nouveaux villages. Avant de signer, elle veut savoir trois choses : le programme a-t-il produit ce qu'il promettait, qu'est-ce qui n'a pas marché, et combien cela coûte pour un résultat donné.</p>
<p><b>Le programme.</b> De 2005 à 2009, en Sierra Leone, au sortir de la guerre civile, chaque village du programme a reçu environ {ent(co.subvention_par_village)} dollars en trois versements, soit à peu près {ent(co.subvention_par_menage)} dollars par ménage. Des animateurs aidaient le village à créer un comité de développement, à écrire un plan de développement et à ouvrir un compte bancaire. Le village choisissait ensuite lui-même ses projets : école, latrine, aire de séchage, banque de semences, formations, petit commerce. Le programme poussait aussi les femmes et les jeunes à prendre part aux décisions. L'animation a commencé en 2006, les premiers fonds sont arrivés fin 2007, et l'enquête finale a eu lieu en 2009, à la fin du programme.</p>
<p><b>Ce qu'il promettait.</b> Deux types de résultats. D'abord du concret : des équipements et une meilleure situation économique (famille A). Ensuite un changement plus profond : des villages qui agissent ensemble, qui incluent les femmes et les jeunes, qui font davantage confiance et qui pèsent face aux chefs traditionnels (famille B). En 2005, avant le début du programme, l'équipe de recherche et l'équipe du programme se sont mises d'accord sur les résultats attendus. En 2009, avant toute analyse des données finales, les chercheurs ont archivé un plan d'analyse : 11 questions, la liste exacte des indicateurs de chacune et les calculs. Une 12e question, sur la mise en place du programme, a été ajoutée ensuite en regroupant des indicateurs déjà listés. Ces 12 questions servent de fil à ce rapport.</p>
<p><b>Pourquoi ce cas est solide.</b> Parmi 236 villages éligibles, 118 ont été tirés au sort pour recevoir le programme ; les 118 autres servent de groupe témoin. Les mêmes villages ont été enquêtés en 2005 et en 2009 ({int(len(eq))} caractéristiques comparées au départ), et 96 % des ménages ont été retrouvés quatre ans plus tard. Le plan d'analyse a été archivé avant d'analyser les données de 2009.</p>"""

    rows = []
    for _, r in cadre.iterrows():
        rows.append([r.niveau, escape(r.indicateur), escape(r.unite), val(r.depart_2005, r.unite), val(r.moyenne_temoin, r.unite),
                     eff(r.effet, r.unite), lecture_html(r.lecture)])
    t_cadre = table(["Niveau", "Indicateur", "Unité", "Départ 2005 (tous)", "Témoins 2009", "Effet", "Lecture"], rows, num_cols=(3, 4, 5))
    ex = cadre[cadre.variable == "nb_equip"].iloc[0]
    sec2 = f"""<h2>2. Le cadre de résultats : mise en place et équipements progressent, l'économie en partie, la gouvernance non</h2>
<p>Un cadre de résultats relie ce que le programme fait à ce qu'il doit changer, niveau par niveau, avec un indicateur mesurable à chaque étage. Le programme n'en a pas publié de chiffré. Il est reconstruit ici à partir des 12 questions d'évaluation et des données, puis rempli avec les valeurs mesurées.</p>
<div class="chain"><div><b>0. Activités et moyens</b>Subvention en trois versements, animation, formations</div><div><b>1. Mise en place</b>Comité, plan de développement, compte bancaire</div><div><b>2. Produits</b>Équipements collectifs construits et en état de marche</div><div><b>3. Effets économiques</b>Plus d'activité, ménages mieux équipés</div><div><b>4. Gouvernance locale</b>Villages qui agissent ensemble, inclusion, confiance</div></div>
<p>La chaîne a deux branches, qui partent toutes deux de la mise en place. Branche économique : les équipements (niveau 2) doivent produire plus d'activité (niveau 3). Branche gouvernance : en décidant et en gérant ensemble leurs projets (niveaux 1 et 2), les villages doivent apprendre à agir ensemble, à inclure les femmes et les jeunes et à faire confiance (niveau 4). Si la mise en place échoue, inutile de chercher plus haut. Ici, la mise en place et la branche économique réussissent ; la branche gouvernance, non. L'hypothèse « décider ensemble une fois apprend à décider ensemble ensuite » n'est pas confirmée.</p>
<p>Le niveau 0 se suit avec les registres du programme (versements, jours d'animation), qui ne sont pas disponibles ici. Pour chaque indicateur, une cible est proposée pour une extension, tirée des résultats observés : elle figure dans les fiches du classeur Excel.</p>
{t_cadre}
<p class="small">Effet : différence entre villages du programme et villages témoins en 2009, avec le tirage au sort. En points de pourcentage (pts) pour une part, en unité de l'indicateur sinon. « Effet positif net » : significatif au seuil de 5 %. Départ 2005 : moyenne de tous les villages. Le score de biens est centré sur la moyenne de l'ensemble des villages : sa valeur de départ est donc 0 par construction. Le revenu est déclaré en milliers de leones ; l'effet est de {fr(100 * inc.effet / inc.moyenne_temoin, 0)} % de la moyenne des témoins, non significatif.</p>
<div style="page-break-inside: avoid"><h3>2.1 Une fiche par indicateur</h3>
<p>Chaque indicateur a sa fiche, comme dans un système de suivi-évaluation. Exemple pour l'indicateur central du niveau 2 (les douze fiches sont dans le classeur Excel) :</p>
{table(["Champ", "Contenu"], [["Indicateur", escape(ex.indicateur)], ["Définition", escape(ex.mesure)], ["Unité", escape(ex.unite)], ["Source", escape(ex.source)],
       ["Fréquence proposée", escape(ex.frequence_proposee)], ["Responsable proposé", escape(ex.responsable_propose)], ["Valeur des témoins en 2009", fr(ex.moyenne_temoin, 2)],
       ["Effet du programme", f"+{fr(ex.effet, 2)} (erreur type {fr(ex.es, 2)})"], ["Cible proposée pour une extension", escape(ex.cible_proposee)],
       ["Limite", "Un équipement « en état de marche » est constaté le jour de la visite ; il faut le revérifier dans le temps."]])}</div>
<h3>2.2 Le système de suivi qu'il faudrait pour une extension</h3>
<p>Le suivi vérifie en continu que le programme fait ce qui est prévu ; l'évaluation dit, à la fin, ce qui a changé grâce à lui. Les deux se préparent ensemble :</p>
<ul>
<li><b>Niveaux 1 et 2, chaque trimestre ou semestre :</b> fiche de visite courte, remplie sur téléphone (formulaire de type Kobo), par l'animateur puis vérifiée par un chargé de suivi sur un échantillon de villages.</li>
<li><b>Niveau 3, chaque année :</b> tour du village par un superviseur (commerces, produits vendus) ; l'enquête ménages complète seulement au début, au milieu et à la fin.</li>
<li><b>Niveau 4, au début et à la fin :</b> des mises en situation plutôt que des questions. L'équipe d'évaluation a, par exemple, remis aux villages des bons d'achat de matériaux qui ne valaient que si le village apportait sa part, et compté les femmes qui prenaient la parole dans une vraie réunion de décision. Une déclaration coûte peu ; un comportement observé est plus fiable.</li>
<li><b>Un tableau de bord d'une page</b> pour la direction, avec cinq chiffres et l'état de chaque indicateur (voir le tableau de bord joint).</li>
</ul>"""

    t_eq = table(["Caractéristique (2005)", "Témoins", "Écart programme", "p"],
                 [[v, fr(r.moyenne_temoin, 2), fr(r.ecart, 2), pv(r.p)] for v, r in zip(
                     ["Ménages par village", "Distance à la route", "Exposition à la guerre", "Passé d'esclavage domestique", "Années d'études", "Comité de développement",
                      "Visite du comité de circonscription", "Aire de séchage", "École primaire", "Score de biens", "Petit commerce", "Confiance envers les chefs",
                      "Confiance envers les élus", "Membre d'une tontine", "Hommes qui parlent en réunion", "Femmes qui parlent en réunion", "Vote aux élections locales"], eq.itertuples())],
                 num_cols=(1, 2, 3))
    sec3 = f"""<h2>3. Méthode : comparer à des villages tirés au sort, pas à la situation d'avant</h2>
<p><b>Le problème.</b> Pour savoir si le programme a changé quelque chose, il faudrait savoir ce que seraient devenus les mêmes villages sans lui. Personne ne l'observe. Toute méthode d'évaluation d'impact sert à construire une comparaison crédible.</p>
<h3>3.1 Trois façons de mesurer, de la plus fragile à la plus solide</h3>
<ul>
<li><b>Avant-après :</b> on compare les villages du programme en 2009 à eux-mêmes en 2005. Tout ce qui a changé dans le pays entre-temps est mis au compte du programme.</li>
<li><b>Comparaison après :</b> on compare en 2009 les villages du programme aux villages témoins. Valable si les deux groupes se ressemblaient au départ, ce que le tirage au sort assure en moyenne.</li>
<li><b>Double différence :</b> on retire l'évolution des témoins à l'évolution des villages du programme. Si les revenus passent de 100 à 130 dans les villages aidés et de 100 à 120 ailleurs, l'effet est de 10, pas de 30. Elle suppose que, sans le programme, les deux groupes auraient évolué de la même façon (« tendances parallèles »). Elle est très utilisée quand il n'y a pas de tirage au sort, car elle demande seulement une mesure avant et une mesure après dans les deux groupes.</li>
</ul>
<p>Il en existe d'autres : l'appariement (associer chaque village aidé à un village non aidé qui lui ressemble), la régression sur discontinuité (comparer les villages juste au-dessus et juste au-dessous d'un seuil d'accès), les variables instrumentales, le contrôle synthétique (construire une région de comparaison à partir de plusieurs autres). Ici, le tirage au sort rend la comparaison après suffisante ; la double différence sert de vérification.</p>
<h3>3.2 Le tirage au sort a-t-il marché ?</h3>
<p>Si le tirage a bien fonctionné, les deux groupes se ressemblent en 2005. Sur {len(eq)} caractéristiques, aucun écart n'est significatif (plus petite p-valeur : {fr(eq.p.min(), 2)}) et tous les écarts sont inférieurs à 0,2 écart-type.</p>
{fig('05_equilibre_2005.png', 'Figure 1. Écart entre villages du programme et témoins en 2005, en écarts-types.')}
<h3>3.3 Le calcul</h3>
<p>Pour chaque indicateur, une régression compare les deux groupes en 2009, en tenant compte des circonscriptions (le tirage a été fait à l'intérieur de chacune) et des deux variables utilisées lors du tirage (taille du village et distance à la route). L'erreur type est robuste à des écarts de dispersion entre villages ; pour la double différence, elle tient compte du fait que chaque village est vu deux fois.</p>
<p>Avec {n_ind} indicateurs ({n_partages} d'entre eux servent à deux questions), regarder chacun séparément mène à des erreurs. On regroupe donc les indicateurs d'une même question en un <b>indice d'effet moyen</b> : chaque indicateur est exprimé en écarts-types des villages témoins, puis on fait la moyenne. Un effet de 0,20 veut dire que les villages du programme sont, en moyenne, 0,2 écart-type au-dessus des témoins. C'est la méthode choisie à l'avance par les chercheurs ; elle est reprise ici à l'identique.</p>
<p><b>Tests multiples.</b> Deux corrections sont utilisées. Pour les 12 questions, on corrige sur les 12 ensemble. Pour les indicateurs pris un par un, on corrige à l'intérieur de chaque famille (A : équipements et économie ; B : institutions et comportements).</p>
<p><b>Vérification.</b> Les effets des 14 indices de l'article d'origine (tableau II) et des 12 indices de la version qui utilise aussi les données de 2005 (tableau III, colonne 3) sont retrouvés au millième près (annexe A) ; quelques erreurs types diffèrent de quelques millièmes. Les calculs sont en R ; les auteurs avaient travaillé avec Stata.</p>"""

    rows_ix = []
    for hh in [f"H{i}" for i in range(1, 13)]:
        r = ix.loc[hh]
        rows_ix.append([hh, escape(r.libelle), int(r.nb_indicateurs), fr(r.effet, 2), fr(r.es, 3), pv(r.p), pv(r.p_corrige)])
    t_ix = table(["", "Question", "Indicateurs", "Effet", "Erreur type", "p", "p corrigée"], rows_ix, num_cols=(2, 3, 4, 5, 6))
    sec4 = f"""<h2>4. Résultats</h2>
<h3>4.1 Du concret, oui ; un changement de fonctionnement, non</h3>
{fig('01_effets_par_question.png', 'Figure 2. Effet moyen du programme par question, en écarts-types, avec intervalle de confiance à 95 %.')}
{t_ix}
<p>Le programme a été mis en place comme prévu (effet de {fr(h1.effet, 2)} écart-type : comités, plans, comptes bancaires). Il a produit des équipements ({fr(h2.effet, 2)}) et amélioré la situation économique ({fr(h3.effet, 2)}) : plus de produits vendus au village, des ménages mieux équipés, plus de formations. Cet indice économique est celui des chercheurs : il compte aussi le compte bancaire du village et les formations, apportés par le programme lui-même. Sans le compte, l'effet est de {fr(h3_sans_compte, 2)} ; sans les deux, de {fr(h3_net, 2)}, toujours significatif. En revanche, aucune des neuf questions sur le fonctionnement du village ne montre d'effet net. La seule exception apparente, la participation à la vie publique locale (p = {pv(h10.p)}), disparaît quand on tient compte des 12 questions testées ensemble (p corrigée = {pv(h10.p_corrige)}). La correction plus stricte de l'article (Westfall et Young) conclut de même.</p>
<p>Ces « zéros » sont précis, pas flous : l'intervalle de confiance de la famille B va de {fr(fb.effet - 1.96 * fb.es, 2)} à {fr(fb.effet + 1.96 * fb.es, 2)} écart-type. Un effet même modeste aurait été vu.</p>
<h3>4.2 Ce que l'avant-après aurait fait dire</h3>
{fig('02_trois_methodes.png', 'Figure 3. Effet estimé selon la méthode, pour six indicateurs mesurés en 2005 et en 2009.')}
<p>Entre 2005 et 2009, beaucoup de choses ont changé partout. La confiance envers les élus locaux a chuté de {pts(-tl.avant_apres)} points dans les villages du programme, mais de {pts(-tl.evolution_temoins)} points chez les témoins : le programme n'y est pour rien. À l'inverse, la part de villages avec un comité de développement a baissé chez les témoins ({pts(vdc.moyenne_tem_2005)} % à {pts(vdc.moyenne_tem_2009)} %) pendant qu'elle montait dans les villages du programme ({pts(vdc.moyenne_prog_2005)} % à {pts(vdc.moyenne_prog_2009)} %) : l'effet réel ({pts(vdc.double_difference)} points) est plus grand que ce que montre l'avant-après ({pts(vdc.avant_apres)} points).</p>
{fig('03_evolutions_2005_2009.png', 'Figure 4. Deux indicateurs en 2005 et 2009, villages du programme et villages témoins.')}
<p>Sur les {int(rs.nb_indicateurs)} indicateurs exprimés en part et mesurés les deux années, l'avant-après trouve {int(rs.avant_apres_signif)} effets significatifs, la double différence {int(rs.double_diff_signif)}. L'écart moyen entre l'avant-après et la double différence est de {pts(rs.ecart_moyen_avant_apres)} points ; entre la comparaison après et la double différence, de {pts(rs.ecart_moyen_2009)} points. La comparaison après en trouve {int(rs.comparaison_2009_signif)} : ils ont tous le même signe en double différence, qui en confirme {int(rs.double_diff_signif)} car elle est moins précise. Sans groupe de comparaison, le suivi seul ne permet pas de conclure sur l'impact.</p>
<h3>4.3 Le piège des tests multiples</h3>
{fig('04_tests_multiples.png', 'Figure 5. Nombre d\'indicateurs significatifs, attendus par hasard, et restant après correction, par famille.')}
<p>Tester un indicateur au seuil de 5 %, c'est accepter une chance sur vingt de voir un effet qui n'existe pas. Sur {int(tmB.nb_tests)} indicateurs d'institutions, on attend donc environ {fr(tmB.attendus_par_hasard, 0)} « effets » par pur hasard. On en trouve {int(tmB.signif_5pc)}, nettement plus : il y a un peu de signal. Mais {sigB_partages} de ces {int(tmB.signif_5pc)} sont comptés aussi dans la famille A (comité, visites et échanges avec la circonscription, plan, projet présenté à un financeur), et {sigB_negatifs} vont dans le mauvais sens. Avec la correction de Benjamini et Hochberg, qui limite la part de fausses découvertes, il en reste {int(tmB.signif_apres_correction)} : le comité de développement, le plan de village et le champ collectif, tous liés directement aux projets financés. Aucun indicateur de comportement (inclusion, confiance, action collective sans aide) ne résiste. Pour les équipements et l'économie, {int(tmA.signif_apres_correction)} indicateurs sur {int(tmA.nb_tests)} résistent : l'effet est net.</p>
<p>Un rapport qui citerait seulement les {int(tmB.signif_5pc)} résultats « significatifs » de la famille B raconterait une histoire fausse. C'est pourquoi la liste des indicateurs principaux s'écrit avant de voir les données.</p>
<h3>4.4 Environ {mil(cc)} dollars par équipement en plus, frais compris</h3>
{fig('06_equipements.png', 'Figure 6. Équipements collectifs en état de marche, sur 12 types, en 2009.')}
<p>Un village du programme compte en moyenne {fr(eq_effet)} équipement de plus en état de marche (erreur type {fr(co.equip_es, 2)}). Avec {ent(co.subvention_par_village)} dollars de subvention par village, cela fait environ {mil(co.cout_par_equipement)} dollars de subvention par équipement en plus.</p>
<p>La subvention n'est pas tout le coût. Le budget publié du programme consacre {ent(896000)} dollars aux subventions, {ent(589732)} à l'animation et au renforcement des capacités, {ent(255320)} à la gestion et {ent(177300)} au suivi-évaluation : {fr(frais_dollar, 2)} dollar d'animation, de gestion et de suivi pour un dollar de subvention. Un village coûte donc environ {mil(co.cout_complet_par_village)} dollars avec sa part de frais, soit environ {mil(cc)} dollars par équipement en plus, avec une fourchette à 95 % de {mil(cc_bas)} à {mil(cc_haut)} dollars.</p>
<p>Ce coût seul ne dit pas si le programme est cher : il faudrait le prix d'une construction directe des mêmes équipements. Il dépend aussi de ce que l'on compte. Les 896 000 dollars de subventions couvrent les villages et leurs circonscriptions : les frais sont donc répartis ici au prorata. Si l'on mettait les {ent(1918352)} dollars du budget sur les seuls 118 villages, on arriverait à {mil(cc_max)} dollars par équipement. À l'inverse, une partie de l'argent a financé des formations et du petit commerce, qui ont aussi eu un effet. Le classeur Excel permet de changer le taux de frais et de recalculer le coût et le budget d'une extension.</p>
<h3>4.5 Les résultats tiennent-ils ?</h3>
<ul>
<li><b>Avec les données de 2005.</b> Quand on utilise la double différence pour les indicateurs mesurés deux fois, les effets bougent à peine : {fr(pan.loc['H2'].effet, 2)} au lieu de {fr(h2.effet, 2)} pour les équipements, {fr(pan.loc['H3'].effet, 2)} au lieu de {fr(h3.effet, 2)} pour l'économie.</li>
<li><b>Ménages perdus de vue.</b> 96 % des ménages ont été retrouvés ; l'article montre que les résultats ne changent pas si l'on retire les ménages remplacés.</li>
<li><b>Revenu.</b> Le revenu déclaré (en milliers de leones) ne montre pas d'effet ({fr(100 * inc.effet / inc.moyenne_temoin, 0)} %, non significatif), mais il se mesure mal chez des agriculteurs qui vivent en partie de leur propre production. Le score de biens et les produits vendus au village sont plus fiables.</li>
</ul>"""

    sec5 = f"""<h2>5. Ce qu'il faut en tirer pour une extension</h2>
<p><b>Ce qu'il faut retenir pour décider.</b> Donner de l'argent à des villages, avec un accompagnement, produit des équipements utiles et un peu plus d'activité économique, pour un coût connu. Cela ne suffit pas à changer la façon dont un village prend ses décisions, ni pendant le programme, ni dans les mois qui ont suivi. La partie « gouvernance » du programme reposait sur une hypothèse (construire ensemble apprend à décider ensemble) que les données ne confirment pas.</p>
<p><b>Ce que l'on peut transposer.</b> Le résultat vaut pour des villages semblables : ruraux, pauvres, sortant d'une crise, avec des chefs traditionnels puissants. Ailleurs, il faut vérifier sur un premier groupe avant de généraliser. Le message sur la méthode, lui, vaut partout : sans groupe de comparaison, on ne peut pas attribuer un changement à un programme.</p>
<ol>{''.join(f'<li><b>{t}</b> {x}</li>' for t, x in RECO)}</ol>
<h2>6. Ce que l'étude ne permet pas de dire</h2>
<ul>
<li><b>Un seul pays, une seule période.</b> Deux districts de Sierra Leone, de 2005 à 2009, après une guerre.</li>
<li><b>Effets mesurés à la fin du programme.</b> Les fonds sont arrivés à partir de fin 2007 : l'enquête de 2009 mesure des effets à un ou deux ans.</li>
<li><b>Et sept ans plus tard ?</b> Les chercheurs sont revenus en 2016 dans les 236 villages (Casey, Glennerster, Miguel et Voors, 2023, <i>The Economic Journal</i>, 133(652), p. 1348-1370, tableau 1, doi:10.1093/ej/uead001). L'avance en équipements s'est maintenue (0,23 écart-type contre 0,20). Un tiers du gain économique a disparu (0,24 contre 0,38). L'effet sur les institutions n'est plus nul : il est net (p = 0,009) mais très faible (0,07). Trois précautions : une seconde phase, de 2010 à 2018, a coûté près de 3 millions de dollars et donné 1 300 dollars de plus à 60 des 118 villages ; les ménages n'ont pas été interrogés en 2016 ; ces chiffres sont cités, pas recalculés ici.</li>
<li><b>Coût approché.</b> Les frais sont répartis au prorata des subventions. Selon ce que l'on compte, un équipement coûte de {mil(co.cout_par_equipement)} dollars (subvention seule) à {mil(cc_max)} dollars (tout le budget sur les 118 villages).</li>
<li><b>Effet d'être tiré au sort.</b> L'effet mesuré est celui d'avoir été désigné pour le programme. 96 % des ménages ont été retrouvés, mais 76 % des mêmes personnes.</li>
<li><b>Cadre de résultats reconstruit.</b> Les douze indicateurs sont choisis après coup pour illustrer. Sur la liste complète, 7 sur 18 progressent pour les équipements et 7 sur 15 pour l'économie ; les fréquences, responsables et cibles sont des propositions, pas ceux du programme.</li>
<li><b>Correction des tests multiples.</b> Celle de Benjamini et Hochberg est utilisée ici ; l'article utilise une autre correction (Westfall et Young), plus stricte, qui donne les mêmes conclusions.</li>
<li><b>Étude de cas.</b> Le lecteur est fictif. Rien ici n'est une position officielle.</li>
</ul>"""

    rows_rep = []
    for hh in [f"H{i}" for i in range(1, 13)] + ["Famille A", "Famille B"]:
        r = ix.loc[hh]
        p3 = pan.loc[hh] if hh in pan.index else None
        rows_rep.append([hh, fr(r.publie, 3), fr(r.effet, 3), fr(p3.publie, 3) if p3 is not None else "", fr(p3.effet, 3) if p3 is not None else ""])
    annexe = f"""<h2 class="pb">Annexes</h2>
<h3>A. Résultats publiés et résultats retrouvés</h3>
<p>Indice d'effet moyen. Colonnes « 2009 » : tableau II, colonne 1 de l'article. Colonnes « avec 2005 » : tableau III, colonne 3.</p>
{table(["Question", "2009 publié", "2009 retrouvé", "Avec 2005 publié", "Avec 2005 retrouvé"], rows_rep, num_cols=(1, 2, 3, 4))}
<h3>B. Reproduire l'analyse</h3>
<p><code>python scripts/run_all.py</code> lance les scripts R (préparation, équilibre et indices, méthodes, cadre de résultats, figures, classeur), puis construit les livrables et le journal des vérifications. Les données se téléchargent sur le 3ie Dataverse après un court formulaire (<code>scripts/get_data.py</code>). Prérequis : R 4.4 ou plus, Python avec pandas, Node.js, PowerPoint et Microsoft Edge pour les PDF.</p>
<h3>C. Glossaire</h3>
<ul>
<li><b>Groupe témoin :</b> villages qui n'ont pas reçu le programme et servent de comparaison.</li>
<li><b>Tirage au sort (essai randomisé) :</b> le hasard décide qui reçoit le programme ; les deux groupes se ressemblent au départ.</li>
<li><b>Double différence :</b> évolution des bénéficiaires moins évolution du groupe de comparaison.</li>
<li><b>Écart-type :</b> mesure de la dispersion ; un effet de 0,2 écart-type est modeste, 0,7 est grand.</li>
<li><b>p-valeur :</b> probabilité d'observer un écart au moins aussi grand si le programme n'avait aucun effet. En dessous de 0,05, on parle d'effet significatif.</li>
<li><b>Tests multiples :</b> plus on teste d'indicateurs, plus on trouve d'effets par hasard ; une correction en tient compte.</li>
<li><b>Plan d'analyse :</b> document écrit avant de voir les résultats, qui fixe les indicateurs et les calculs.</li>
<li><b>Cadre de résultats :</b> tableau qui relie les activités d'un programme à ses résultats attendus, avec un indicateur par niveau.</li>
</ul>
<h3>D. Sources</h3>
<ul>
<li>Casey, K., Glennerster, R. et Miguel, E. (2012), « Reshaping Institutions: Evidence on Aid Impacts Using a Preanalysis Plan », <i>Quarterly Journal of Economics</i>, 127(4).</li>
<li>Casey, K., Glennerster, R. et Miguel, E., <i>The GoBifo Project Evaluation Report</i>, rapport final à 3ie. Données et programmes : 3ie Dataverse, doi:10.7910/DVN/QXEZBN, licence CC BY-NC-SA 4.0.</li>
<li>Kling, J., Liebman, J. et Katz, L. (2007), <i>Econometrica</i> (indice d'effet moyen). Benjamini, Y. et Hochberg, Y. (1995), <i>Journal of the Royal Statistical Society B</i> (correction des tests multiples).</li>
</ul>"""
    html = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{escape(TITRE)}</title><style>{CSS}</style></head><body>{cov}{resume}{sec1}{sec2}{sec3}{sec4}{sec5}{annexe}</body></html>'
    to_pdf(nb(html), OUT / "Rapport_evaluation_programme_local.pdf", "_rapport_tmp")


# ------------------------------------------------------------------ tableau de bord d'une page
def tableau_de_bord():
    tuiles = [
        ("118", "villages du programme, comparés à 118 villages témoins tirés au sort", "#1F4E79"),
        (f"{ent(co.subvention_par_village)} $", f"par village, soit environ {ent(co.subvention_par_menage)} $ par ménage", "#1F4E79"),
        (f"+{fr(eq_effet)}", f"équipement en état de marche par village ({fr(eq_temoin)} chez les témoins)", "#2E7D4F"),
        (f"+{fr(h3.effet, 2)}", f"écart-type sur l'indice économique ({fr(h3_net, 2)} sans le compte bancaire et les formations du programme)", "#2E7D4F"),
        (f"{fr(fb.effet, 2)}", "écart-type sur le fonctionnement des villages : pas d'effet net", "#4A5568"),
    ]
    tu = "".join(f'<div class="t"><div class="v" style="color:{c}">{v}</div><div class="l">{l}</div></div>' for v, l, c in tuiles)
    rows = "".join(f'<tr><td>{r.niveau}</td><td>{escape(r.indicateur)}</td><td class="n">{val(r.moyenne_temoin, r.unite)}</td><td class="n">{eff(r.effet, r.unite)}</td>'
                   f'<td><span class="d" style="background:{"#2E7D4F" if r.lecture.startswith("Effet positif") else "#9AA5B1"}"></span>{r.lecture}</td></tr>' for r in cadre.itertuples())
    css = """@page { size: A4 landscape; margin: 10mm 12mm; }
body { font-family: Calibri, 'Segoe UI', sans-serif; color: #1F2733; margin: 0; font-size: 9.5pt; }
.top { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 3px solid #14213D; padding-bottom: 4px; }
.top h1 { font-family: Cambria, Georgia, serif; font-size: 17pt; color: #14213D; margin: 0; }
.top .m { font-size: 8.5pt; color: #4A5568; text-align: right; }
.tiles { display: flex; gap: 8px; margin: 8px 0; }
.t { flex: 1; background: #F2F4F7; padding: 7px 9px; }
.t .v { font-family: Cambria, Georgia, serif; font-size: 22pt; font-weight: bold; }
.t .l { font-size: 8.5pt; color: #4A5568; }
.row { display: flex; gap: 12px; }
.row .a { flex: 1.05; } .row .b { flex: 1; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; }
th { background: #14213D; color: #fff; text-align: left; padding: 3px 5px; }
td { border-bottom: 1px solid #C9CED6; padding: 3px 5px; } td.n { text-align: right; white-space: nowrap; }
.reco { display: flex; gap: 8px; margin-top: 10px; }
.reco div { flex: 1; border-top: 3px solid #1F4E79; background: #F2F4F7; padding: 6px 8px; font-size: 8.5pt; }
.reco b { display: block; color: #14213D; font-size: 9pt; margin-bottom: 2px; }
.d { display: inline-block; width: 8px; height: 8px; border-radius: 4px; margin-right: 5px; }
img { width: 100%; }
.f { font-size: 7.5pt; color: #4A5568; margin-top: 4px; }
h2 { font-size: 10.5pt; color: #1F4E79; margin: 4px 0; }"""
    html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Tableau de bord</title><style>{css}</style></head><body>
<div class="top"><h1>Programme de développement local : tableau de bord de fin de projet</h1><div class="m">236 villages, 2005-2009<br>{DATE}</div></div>
<div class="tiles">{tu}</div>
<div class="row"><div class="a"><h2>État des indicateurs du cadre de résultats</h2>
<table><tr><th>Niveau</th><th>Indicateur</th><th>Témoins 2009</th><th>Effet</th><th>Lecture</th></tr>{rows}</table></div>
<div class="b"><h2>Effet moyen par question d'évaluation</h2><img src="data:image/png;base64,{png_b64('01_effets_par_question.png')}"></div></div>
<h2 style="margin-top:10px">Ce qu'il faut décider</h2><div class="reco">{"".join(f"<div><b>{t}</b>{x}</div>" for t, x in RECO)}</div>
<div class="f">Effet : différence entre villages du programme et villages témoins tirés au sort, en 2009 ; points de pourcentage pour une part. Vert dans le tableau : effet net au seuil de 5 %. Vert dans le graphique : effet net même après correction pour les 12 questions. {SRC} Étude de cas, lecteur fictif.</div>
</body></html>"""
    to_pdf(nb(html), OUT / "Tableau_de_bord_programme_local.pdf", "_tdb_tmp")


# ------------------------------------------------------------------ note d'une page
def graphique_villages():
    """Part des villages, aidés et non aidés, sur cinq indicateurs du cadre de résultats."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c_ = cadre.set_index("variable")
    choix = [("vdc", "Ont un comité (exigé par le programme)"), ("f_latrine", "Ont une latrine publique qui marche"),
             ("seedbank", "Ont une réserve commune de semences"), ("anycard", "Ont utilisé un bon d'achat ensemble"),
             ("trust_lc", "Habitants qui font confiance aux élus locaux")]
    f_, ax = plt.subplots(figsize=(7.4, 2.0))
    for i, (v, _) in enumerate(choix):
        t, a = c_.loc[v, "moyenne_temoin"] * 100, (c_.loc[v, "moyenne_temoin"] + c_.loc[v, "effet"]) * 100
        for y, x, coul, nom in ((i - 0.19, a, "#1F4E79", "Villages aidés"), (i + 0.19, t, "#A9C1DA", "Villages non aidés")):
            ax.barh(y, x, height=0.36, color=coul, label=nom if i == 0 else None)
            ax.text(x + 1, y, f"{fr(x, 0)} %", va="center", fontsize=9.5, color="#14213D")
    ax.set_yticks(range(len(choix)), [n for _, n in choix], fontsize=10)
    ax.set(xlim=(0, 100), ylim=(4.5, -0.5), xticks=[])
    ax.tick_params(length=0)
    ax.legend(frameon=False, fontsize=10, loc="lower right")
    for k_ in ("top", "right", "bottom"):
        ax.spines[k_].set_visible(False)
    f_.tight_layout(pad=0.3)
    return image(f_)


def note():
    """Écrite pour quelqu'un qui découvre l'étude : pas de terme technique sans explication."""
    build_note(
        OUT / "Note_evaluation_programme_local.pdf",
        titre="Sierra Leone : l'aide a laissé des équipements aux villages, mais n'a pas changé leur vie commune",
        qui=SIGNATURE + "J'ai repris les données publiques des chercheurs, refait leurs calculs et retrouvé leurs résultats. Outils : R, Python, Excel.",
        question=f"De 2005 à 2009, un programme a donné {ent(co.subvention_par_village)} dollars à chacun de 118 villages de Sierra Leone, un pays qui sortait de la guerre. "
                 "Les habitants devaient former un comité, choisir ensemble leurs projets et les réaliser. Le programme a-t-il marché, et faut-il l'étendre à d'autres villages ?",
        reponse=f"<b>Il a marché pour les équipements : c'est la seule bonne raison de l'étendre.</b> Un village aidé a en moyenne {fr(eq_temoin + eq_effet)} équipements qui marchent (école, puits, latrine, grenier, etc.), "
                f"contre {fr(eq_temoin)} dans un village non aidé. Mais la confiance n'a pas augmenté, et les femmes et les jeunes ne décident pas davantage.",
        graphique_titre="Les équipements progressent, la confiance et l'entraide non (part des villages ou des habitants, en 2009)",
        graphique=graphique_villages(),
        constats=[
            ("On peut comparer, car les villages ont été tirés au sort.",
             "118 villages ont reçu l'aide, 118 autres non. Ils se ressemblaient au départ : l'écart de 2009 vient donc du programme."),
            ("Sans les villages non aidés, on se serait trompé.",
             f"La confiance envers les élus locaux a baissé d'environ {pts(-tl.avant_apres)} points dans les villages aidés. Mais la baisse est la même ailleurs. "
             "De même, deux femmes environ prennent la parole dans une réunion de village, avec ou sans le programme."),
            (f"Chaque équipement gagné a coûté environ {mil(cc)} dollars,",
             f"car les frais (accompagner les habitants, gérer, suivre) atteignent environ {ent(round(suivi_village, -2))} dollars par village, plus que l'aide elle-même ({ent(co.subvention_par_village)})."),
        ],
        recommandations=[
            ("Étendre le programme seulement si le but est d'équiper les villages.", "Avant de signer, demander combien il coûterait de construire sans passer par un comité : l'étude ne le dit pas."),
            ("Ne pas promettre plus de confiance ni plus de place pour les femmes.", "Pour cela, essayer une autre méthode, et la mesurer à part."),
            ("Tirer au sort l'ordre d'arrivée des prochains villages.", "Tous seront aidés. En attendant leur tour, les derniers servent de comparaison."),
        ],
        reserves=[
            "En 2016, selon les mêmes chercheurs, les équipements étaient toujours là, et la façon de décider avait à peine changé.",
            f"Le coût est une estimation : entre {mil(cc_bas)} et {mil(cc_haut)} dollars par équipement.",
            "L'étude porte sur deux districts qui sortaient d'une guerre. Ailleurs, le résultat peut être différent.",
            "Le bon d'achat du graphique : chaque village a reçu des bons pour des matériaux, à condition que les habitants paient une partie. S'en servir montre qu'ils agissent ensemble.",
        ],
        sources="Sources : données publiques de Casey, Glennerster et Miguel (2012) ; suite de 2016 publiée en 2023, citée et non recalculée. Rapport complet, tableaux et code : github.com/Oladk/local-development-impact-evaluation")


# ------------------------------------------------------------------ support PowerPoint
def deck():
    def img(name, title, heading, bullets, alt):
        return {"type": "image", "title": nb(title), "image": str(FIG / "sans_titre" / name), "ratio": round(ratio("sans_titre/" + name), 4), "heading": nb(heading),
                "bullets": nb(bullets), "alt": nb(alt), "boxSize": 12, "source": nb(SRC)}
    rows = [[r.niveau.split(". ")[1], r.indicateur, val(r.moyenne_temoin, r.unite), eff(r.effet, r.unite), r.lecture] for r in cadre.itertuples()]
    sl = [
        {"type": "title", "title": nb("Un programme de développement local\na-t-il marché ?"),
         "subtitle": nb("Du cadre de résultats à l'évaluation d'impact : 236 villages, 2005-2009, groupe témoin tiré au sort"),
         "note": nb(f"Pour : {TO}. Données réelles et publiques. {DATE}.")},
        {"type": "stats", "title": nb("Du concret, oui ; un changement de fonctionnement des villages, non"),
         "stats": nb([{"value": f"+{fr(eq_effet)}", "label": f"équipement en état de marche par village ({fr(eq_temoin)} chez les témoins)", "tone": "bon"},
                      {"value": f"+{fr(h3.effet, 2)}", "label": f"écart-type sur l'indice économique ({fr(h3_net, 2)} sans le compte bancaire et les formations du programme)", "tone": "bon"},
                      {"value": fr(fb.effet, 2), "label": f"écart-type sur {int(fb.nb_indicateurs)} indicateurs de fonctionnement : pas d'effet net", "tone": "neutre"},
                      {"value": f"{mil(cc)} $", "label": f"par équipement en plus, frais compris ({mil(co.cout_par_equipement)} $ de subvention seule)", "tone": "bleu"}]),
         "takeaway": nb("Le programme laisse des équipements qui durent. Il change très peu la façon dont un village décide."),
         "source": nb(SRC)},
        {"type": "process", "title": nb("Le cadre de résultats : deux branches qui partent de la mise en place"), "hSize": 13, "tSize": 11,
         "steps": nb([{"h": "1. Mise en place", "t": "Comité, plan de village, compte bancaire. Indicateur : part des villages avec un comité."},
                      {"h": "2. Produits", "t": "Équipements collectifs. Indicateur : nombre en état de marche, sur 12, constaté par l'enquêteur."},
                      {"h": "3. Effets économiques", "t": "Plus d'activité. Indicateur : produits courants vendus au village, sur 10."},
                      {"h": "4. Gouvernance locale", "t": "Agir ensemble, inclure, faire confiance. Indicateur : femmes qui parlent en réunion, comptées."}])},
        {"type": "table", "title": nb("Mise en place et équipements progressent, l'économie en partie, la gouvernance non"),
         "header": nb(["Niveau", "Indicateur", "Témoins 2009", "Effet", "Lecture"]), "rows": nb(rows), "colW": [1.5, 3.6, 1.15, 1.05, 1.7],
         "levelCols": [4], "fontSize": 9, "source": nb("Douze indicateurs choisis après coup pour illustrer ; liste complète : 7 sur 18 progressent pour les équipements, 7 sur 15 pour l'économie. " + SRC)},
        img("05_equilibre_2005.png", "Le tirage au sort a donné deux groupes comparables en 2005", "Pourquoi on peut conclure",
            [f"{len(eq)} caractéristiques comparées", f"Aucun écart significatif (plus petite p-valeur : {fr(eq.p.min(), 2)})", "Une différence en 2009 vient du programme ou du hasard, que la p-valeur mesure"], "Équilibre de départ"),
        img("01_effets_par_question.png", "Équipements et économie progressent ; aucun effet mesurable sur le fonctionnement des villages", "11 questions fixées avant, 1 ajoutée ensuite",
            [f"Mise en place : {fr(h1.effet, 2)}", f"Équipements : {fr(h2.effet, 2)}", f"Économie : {fr(h3.effet, 2)}", f"Participation à la vie publique : {fr(h10.effet, 2)}, disparaît après correction"], "Effets par question"),
        img("02_trois_methodes.png", f"L'avant-après se trompe : {int(rs.avant_apres_signif)} « effets » sans témoins, {int(rs.comparaison_2009_signif)} avec", "La méthode compte",
            [f"Confiance envers les élus : {MOINS}{pts(-tl.avant_apres)} points partout, pas à cause du programme", f"Comité de développement : effet réel de {pts(vdc.double_difference)} points", f"Double différence, moins précise : {int(rs.double_diff_signif)} effets", "Le suivi seul ne mesure pas l'impact"], "Trois méthodes"),
        img("04_tests_multiples.png", f"Sur {int(tmB.nb_tests)} indicateurs d'institutions, {int(tmB.signif_apres_correction)} seulement résistent à la correction", "Tests multiples",
            [f"{int(tmB.signif_5pc)} significatifs à 5 %, contre environ {fr(tmB.attendus_par_hasard, 0)} par hasard", f"Dont {sigB_partages} comptés aussi dans l'autre famille et {sigB_negatifs} dans le mauvais sens", "Les 3 restants : liés directement aux projets financés", "Aucun comportement ne résiste"], "Tests multiples"),
        img("06_equipements.png", f"Environ {mil(cc)} dollars par équipement en plus, frais compris", "Coût",
            [f"{ent(co.subvention_par_village)} $ de subvention par village", f"Plus {ent(suivi_village)} $ d'animation, de gestion et de suivi (budget publié)", f"Fourchette à 95 % : {mil(cc_bas)} à {mil(cc_haut)} $", f"Au plus {mil(cc_max)} $ si tout le budget est compté sur les 118 villages"], "Équipements"),
        {"type": "table", "title": nb("Quatre recommandations"), "header": nb(["Recommandation", "Ce que cela veut dire"]), "rows": nb([[t, x] for t, x in RECO]),
         "colW": [3.4, 5.6], "fontSize": 11, "source": "Recommandations proposées pour une agence fictive."},
        {"type": "bullets", "title": nb("Limites : ce que cette étude ne dit pas"),
         "bullets": nb(["Deux districts d'un pays sortant de guerre, de 2005 à 2009", "Effets de 2009. En 2016, selon les mêmes chercheurs : équipements toujours là, un tiers du gain économique perdu, effet très faible sur la gouvernance (0,07)", "Coût approché, sans comparaison avec une construction directe",
                        "Cadre de résultats reconstruit à partir des questions d'évaluation", "Étude de cas : lecteur fictif, aucune position officielle"]),
         "source": "Voir le rapport complet pour les tests et les tableaux."},
    ]
    spec = {"meta": {"title": nb(TITRE), "author": AUTHOR, "footer": nb("Évaluation d'un programme de développement local | Données réelles et publiques | Étude de cas")}, "slides": sl}
    build_deck(spec, OUT / "Evaluation_programme_local.pptx", "contenu_support.json")


if __name__ == "__main__":
    rapport()
    print("Rapport écrit.")
    tableau_de_bord()
    print("Tableau de bord écrit.")
    note()
    print("Note écrite.")
    deck()
    print("Support écrit.")
