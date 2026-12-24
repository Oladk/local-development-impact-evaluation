# Journal des vérifications

Produit par `scripts/check_results.py`. Les chiffres clés sont recalculés en Python (pandas, statsmodels) à partir des données propres, indépendamment des scripts R. 24 vérifications sur 24 réussies.

| Vérification | Attendu | Obtenu | Résultat |
|---|---|---|---|
| Villages enquêtés en 2005 et en 2009 | 236 et 236 | 236 et 236 | OK |
| Villages tirés au sort pour le programme | 118 | 118 | OK |
| Équilibre 2005, ménages par village : écart (article, tableau I : 0,298) | 0,298 | 0.298 | OK |
| Effet en 2009 sur « vdc », recalculé en Python | 0.3989 | 0.3989 | OK |
| Effet en 2009 sur « bank_acct », recalculé en Python | 0.7061 | 0.7061 | OK |
| Effet en 2009 sur « f_latrine », recalculé en Python | 0.2084 | 0.2084 | OK |
| Effet en 2009 sur « trust_lc », recalculé en Python | 0.0093 | 0.0093 | OK |
| Équipements en état de marche en plus par village | 1.0172 | 1.0172 | OK |
| Coût par équipement en plus = subvention ÷ effet | 4588 | 4588 | OK |
| Double différence sur « vdc », recalculée en Python | 0.3398 | 0.3398 | OK |
| Double différence sur « trust_lc », recalculée en Python | 0.0073 | 0.0073 | OK |
| Coût par équipement, frais au prorata (budget 1 918 352 $ pour 896 000 $ de subventions) | 9824 | 9824 | OK |
| Indice économique complet, recalculé en Python | 0.376 | 0.376 | OK |
| Indice économique sans compte ni formations, recalculé en Python | 0.139 | 0.139 | OK |
| Indices 2009 égaux à l'article au millième (tableau II, col. 1) | 14 sur 14 | 14 sur 14 | OK |
| Indices avec 2005 égaux à l'article au millième (tableau III, col. 3) | 12 sur 12 | 12 sur 12 | OK |
| Tests multiples, famille B : significatifs, puis restant après correction | 22 puis 3 | 22 puis 3 | OK |
| Note : une seule page | 1 | 1 | OK |
| Tableau de bord : une seule page | 1 | 1 | OK |
| Rapport : plus de 10 pages | > 10 | 14 | OK |
| Figures : six fichiers | 6 | 6 | OK |
| Classeur : feuilles « Données brutes » et « Données nettoyées » séparées | 2 feuilles | 2 | OK |
| Aucun tiret long dans le code, les tableaux et les livrables | 0 fichier | 0 [] | OK |
| Aucune donnée personnelle ni mention à exclure (liste locale) | 0 fichier | 0 [] | OK |
