# Un programme de développement local a-t-il marché ? Du cadre de résultats à l'évaluation d'impact

**Données réelles et publiques :** enquêtes de 2005 et 2009 dans 236 villages de Sierra Leone, où un programme de développement conduit par les communautés a été attribué par tirage au sort (Casey, Glennerster et Miguel, 3ie Dataverse). Mission fictive : le lecteur est la direction d'une agence de développement qui envisage d'étendre ce type de programme.

**La question.** Le programme a-t-il produit ce qu'il promettait ? Qu'est-ce qui n'a pas marché ? Combien coûte un résultat ? Et quelle méthode faut-il pour le savoir ?

**Ce que montrent les chiffres.**
- Le concret a marché. Un village du programme compte 3,5 équipements collectifs en état de marche sur 12, contre 2,5 chez les villages témoins. L'indice économique des chercheurs progresse de 0,38 écart-type ; de 0,14 sans le compte bancaire et les formations apportés par le programme.
- Aucun effet mesurable sur le fonctionnement des villages. Action collective, inclusion des femmes et des jeunes, confiance : effet moyen de 0,03 écart-type sur 154 indicateurs. 22 indicateurs semblent bouger contre environ 8 attendus par hasard ; après correction il en reste 3, tous liés directement aux projets financés.
- Sept ans plus tard. Les mêmes chercheurs sont revenus en 2016 : l'avance en équipements a tenu, un tiers du gain économique a disparu, l'effet sur la gouvernance est net mais très faible (0,07 écart-type, p = 0,009). Entre-temps, une seconde phase a coûté près de 3 millions de dollars ([Economic Journal, 2023, tableau 1](https://doi.org/10.1093/ej/uead001), chiffres cités, non recalculés).
- Sans groupe témoin, on se serait trompé. La confiance envers les élus semble chuter de 22 points dans les villages du programme ; elle a baissé autant ailleurs. L'avant-après trouve 35 « effets » sur 57 indicateurs, la comparaison avec les témoins en 2009 12, la double différence, moins précise, 6.
- Coût. 4 667 dollars de subvention par village, plus 5 325 d'animation, de gestion et de suivi selon le budget publié : environ 9 800 dollars par équipement en plus, frais répartis au prorata. La subvention seule donne 4 600 dollars ; tout le budget compté sur les 118 villages, 16 000.
- Vérification. Les effets des 26 indices publiés dans l'article d'origine sont retrouvés au millième près, en R, et plusieurs chiffres sont recalculés une seconde fois en Python.

![Effet moyen du programme par question d'évaluation](figures/01_effets_par_question.png)

**Recommandations :**
1. Étendre le programme si le but est d'équiper les villages, après avoir comparé son coût. Viser un équipement de plus par village, pour environ 10 000 dollars. L'étude ne dit pas si une construction directe coûterait moins cher : demander ce prix avant de signer.
2. Ne pas promettre un changement de gouvernance locale avec ce seul programme. Sept ans plus tard, l'effet était très faible (0,07 écart-type). Si l'inclusion des femmes ou l'action collective est un objectif, tester une autre approche, avec sa propre mesure.
3. Écrire le cadre de résultats et le plan d'analyse avant de commencer. Dix à quinze indicateurs, leur valeur de départ, leur cible et la liste des indicateurs principaux : c'est ce qui évite de « chercher jusqu'à trouver ».
4. Évaluer l'extension avec un groupe de comparaison. Tirer au sort l'ordre d'entrée des villages (tous finissent par recevoir le programme). Garder des témoins assez longtemps pour mesurer l'effet durable.

**Livrables :** [note d'une page](livrables/Note_evaluation_programme_local.pdf) · [tableau de bord](livrables/Tableau_de_bord_programme_local.pdf) · [rapport complet](livrables/Rapport_evaluation_programme_local.pdf) · [support de présentation](livrables/Evaluation_programme_local.pdf) ([PowerPoint](livrables/Evaluation_programme_local.pptx)) · [classeur Excel](livrables/Evaluation_programme_developpement_local.xlsx) · [journal des vérifications](docs/journal_des_controles.md)

> **In short (English).** This case study takes a community-driven development programme evaluated by randomised controlled trial (236 villages in Sierra Leone, 2005-2009) and walks from a results framework to an impact evaluation. It reproduces the published mean effects indices exactly (Casey, Glennerster and Miguel, QJE 2012) in R. The programme delivered infrastructure (+1.0 functioning facility per village) and economic gains (0.38 SD, or 0.14 without the bank account and training the programme itself provided), but no measurable change in local institutions in 2009 (0.03 SD over 154 outcomes). The authors' 2016 follow-up found that the infrastructure lead held while the effect on institutions stayed very small. It also shows how a naive before-after comparison and unadjusted multiple testing would have misled a decision maker, and estimates a cost of about 9,800 dollars per additional functioning facility, facilitation, management and monitoring included.

---

## Quelques mots utilisés ici

- **Cadre de résultats.** Le tableau qui relie ce que fait un programme à ce qu'il doit changer, niveau par niveau, avec un indicateur mesurable à chaque étage.
- **Groupe témoin.** Des villages qui n'ont pas reçu le programme et servent de comparaison. Ici, ils ont été désignés par tirage au sort : au départ, les deux groupes se ressemblent.
- **Double différence.** L'évolution des villages du programme moins l'évolution des villages témoins. Elle retire ce qui a changé partout.
- **Écart-type.** L'unité de mesure des effets moyens : 0,2 écart-type est un effet modeste mais réel, 0,7 un grand effet.
- **Tests multiples.** Plus on teste d'indicateurs, plus on trouve d'« effets » par hasard ; la correction de Benjamini et Hochberg en tient compte.

## 1. Une agence doit décider si elle étend le programme

Une agence de développement doit décider si elle étend un programme de développement local : une subvention par village, des comités, des plans de développement, avec l'espoir de changer aussi la façon dont les villages se gouvernent. Elle demande ce que le programme a réellement produit, ce qui n'a pas marché et combien coûte un résultat.

## 2. Le cadre de résultats : mise en place et équipements progressent, l'économie en partie, la gouvernance non

| Niveau | Indicateur | Témoins 2009 | Effet du programme | Lecture |
|---|---|---|---|---|
| 1. Mise en place | Le village a un comité de développement | 46 % | +40 pts | Effet positif net |
| 1. Mise en place | Le village a un plan de développement | 62 % | +30 pts | Effet positif net |
| 1. Mise en place | Le village a un compte bancaire | 8 % | +71 pts | Effet positif net |
| 2. Produits | Équipements collectifs en état de marche | 2,52 | +1,02 | Effet positif net |
| 2. Produits | Latrine publique en état de marche | 46 % | +21 pts | Effet positif net |
| 2. Produits | Banque de semences | 17 % | +17 pts | Effet positif net |
| 3. Effets | Produits courants vendus au village | 4,45 | +0,57 | Effet positif net |
| 3. Effets | Score de biens des ménages | −0,16 | +0,30 | Effet positif net |
| 3. Effets | Revenu monétaire déclaré sur un an (milliers de leones) | 746,94 | −28,34 | Pas d'effet mesurable |
| 4. Gouvernance locale | Le village utilise un bon d'achat qui demande sa propre contribution | 54 % | −2 pts | Pas d'effet mesurable |
| 4. Gouvernance locale | Femmes qui prennent la parole en réunion | 1,88 | −0,20 | Pas d'effet mesurable |
| 4. Gouvernance locale | Fait confiance aux élus locaux | 39 % | +1 pt | Pas d'effet mesurable |

Effet : différence entre villages du programme et villages témoins en 2009 ; en points de pourcentage pour une part. Deux branches partent de la mise en place : la branche économique (niveaux 2 et 3) progresse, la branche gouvernance (niveau 4) non. Ces douze indicateurs sont choisis après coup pour illustrer : sur la liste complète, 7 sur 18 progressent pour les équipements et 7 sur 15 pour l'économie. L'hypothèse « décider ensemble une fois apprend à décider ensemble ensuite » n'est pas confirmée. Les douze fiches indicateurs (définition, source, et fréquence, responsable et cible proposés pour une extension) sont dans le classeur Excel.

## 3. Des données réelles d'un programme tiré au sort

| | |
|---|---|
| Source | Casey, K., Glennerster, R. et Miguel, E., données et programmes de réplication, [3ie Dataverse, doi:10.7910/DVN/QXEZBN](https://doi.org/10.7910/DVN/QXEZBN) |
| Licence | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) et accord d'utilisation du 3ie, qui interdit toute tentative d'identifier des personnes. Les fichiers d'origine ne sont pas copiés ici : `scripts/get_data.py` les télécharge après le formulaire demandé par le Dataverse |
| Plan d'expérience | 236 villages de deux districts, 118 tirés au sort pour le programme, à l'intérieur de chaque circonscription ; enquêtes villages et ménages en 2005 et 2009 ; 96 % des ménages retrouvés |
| Unité d'analyse | Le village : 183 indicateurs distincts (10 servent à deux questions), dont 62 mesurés aussi en 2005 |
| Calendrier | Hypothèses fixées en 2005 avant le programme (11 questions ; la mise en place a été ajoutée ensuite) ; premiers fonds fin 2007 ; enquête finale en 2009, à la fin du programme ; plan d'analyse archivé avant l'analyse des données de 2009 |
| Ce qui manque | Les registres du programme (versements, jours d'animation) ; le cadre de résultats chiffré d'origine, reconstruit ici à partir des 12 questions d'évaluation |

## 4. La méthode : comparer à des villages tirés au sort

- Comparaison avec le groupe témoin en 2009. Régression de chaque indicateur sur le fait d'être dans le programme, avec effets fixes de circonscription (le tirage a été fait à l'intérieur de chacune) et les deux variables du tirage (taille du village, distance à la route). Erreurs robustes.
- Double différence pour les indicateurs mesurés en 2005 et 2009, avec erreurs regroupées par village (chaque village est vu deux fois).
- Indice d'effet moyen (Kling, Liebman et Katz) : chaque indicateur est exprimé en écarts-types des témoins, puis on fait la moyenne par question. C'est la méthode du plan d'analyse des chercheurs, reprise à l'identique.
- Correction des tests multiples de Benjamini et Hochberg : sur les 12 questions ensemble pour les indices, à l'intérieur de chaque famille pour les indicateurs pris un par un.
- Coût par résultat : coût par village (subvention, animation, gestion et suivi, d'après le budget publié) divisé par l'effet sur les équipements, avec un intervalle à 95 %.
- Outils. R pour les analyses (les auteurs avaient travaillé avec Stata) ; Python pour la mise en page des livrables et pour recalculer des chiffres clés comme contrôle.

## 5. Les résultats publiés sont retrouvés

- Le tirage au sort a marché. Sur 17 caractéristiques de 2005, aucun écart significatif entre les groupes (plus petite p-valeur : 0,17).
- Effets publiés retrouvés. Tableau II, colonne 1 (14 indices) et tableau III, colonne 3 (12 indices) de l'article : écart nul au millième sur les effets ; quelques erreurs types diffèrent de quelques millièmes.
- Recalcul indépendant. Effets, double différence et coût recalculés en Python (statsmodels) : voir le [journal des vérifications](docs/journal_des_controles.md).
- Indicateurs partagés. Certains indicateurs répondent à deux questions ; ils comptent dans les deux familles, comme dans l'article.

## 6. Les chiffres clés et où les trouver

| Résultat | Chiffre | Où |
|---|---|---|
| Mise en place (comité, plan, compte) | 0,70 écart-type | rapport 4.1, `tables/02b_indices_2009.csv` |
| Équipements collectifs | 0,20 écart-type | rapport 4.1, `tables/02b_indices_2009.csv` |
| Situation économique | 0,38 écart-type ; 0,14 sans compte ni formations | rapport 4.1, `tables/02b_indices_2009.csv`, `tables/02d_economie_sensibilite.csv` |
| Institutions et comportements (9 questions) | 0,03 écart-type (p = 0,16) | rapport 4.1, `tables/02b_indices_2009.csv` |
| Avant-après, comparaison en 2009, double différence | 35, 12 et 6 effets sur 57 | rapport 4.2, `tables/03b_resume_methodes.csv` |
| Tests multiples, institutions | 22 significatifs, 3 après correction | rapport 4.3, `tables/03d_tests_multiples.csv` |
| Coût par équipement en plus, frais au prorata | environ 9 800 $ (95 % : 7 000 à 16 400 $) | rapport 4.4, `tables/03e_cout.csv` |

## 7. Six graphiques dont le titre dit le message

Six figures dans [`figures/`](figures) : effets par question, trois méthodes comparées, évolutions 2005-2009, tests multiples, équilibre de départ, équipements. Bleu marine en base, rouge seulement pour un vrai problème, vert pour un vrai point fort.

## 8. Ce que l'étude ne permet pas de dire

- Deux districts d'un pays sortant d'une guerre, de 2005 à 2009 : le résultat vaut pour des villages semblables.
- Effets mesurés à la fin du programme, un à deux ans après l'arrivée des fonds. La suite de 2016 est citée, pas recalculée ; une seconde phase (2010-2018, près de 3 millions de dollars) a donné 1 300 dollars de plus à 60 des 118 villages.
- Coût approché : les frais sont répartis au prorata des subventions, qui couvrent aussi les circonscriptions. Sans le prix d'une construction directe, il ne dit pas si le programme est cher.
- Cadre de résultats reconstruit ; fréquences, responsables et cibles proposés, pas ceux du programme.
- L'article utilise une correction des tests multiples plus stricte (Westfall et Young) ; les conclusions sont les mêmes.

## 9. Relancer l'analyse

```
Rscript scripts/install_packages.R
cd scripts/support && npm install && cd ../..
pip install -r requirements.txt
set DATAVERSE_NOM=...   et   set DATAVERSE_EMAIL=...   (formulaire du Dataverse)
python scripts/run_all.py
```

`run_all.py` télécharge les données, lance les six scripts R, nettoie le classeur Excel, construit la note, le tableau de bord, le rapport et le support, écrit ce README, puis écrit `docs/journal_des_controles.md`.

## Carte du dépôt

```
data/raw/        données téléchargées, jamais modifiées (non suivies par git)
data/clean/      fichier village par année avec des noms clairs (écrit par 01_prepare.R)
scripts/         get_data.py, 00 à 06 en R, fix_xlsx.py, build_deliverables.py, build_readme.py, check_results.py, run_all.py
tables/          un CSV par résultat cité
figures/         six PNG, et leurs versions sans titre pour le support (sans_titre/)
livrables/       note, tableau de bord, rapport, support (PowerPoint et PDF), classeur Excel
docs/            journal des vérifications
```

Dans le classeur Excel, la feuille « Données brutes » (colonnes utilisées, valeurs et noms d'origine) est séparée de la feuille « Données nettoyées » ; la feuille « Calcul du coût » contient des formules : on change les cellules jaunes et tout se recalcule.

## Licence

Code sous licence MIT. Les données et les feuilles de données du classeur restent sous CC BY-NC-SA 4.0 (Casey, Glennerster et Miguel, 3ie). Étude de cas indépendante : le lecteur est fictif et rien ici n'engage une institution.
