# Étape 6. Classeur Excel. « Données brutes » (telles que fournies par les auteurs) et « Données nettoyées » sont séparées.
# La feuille « Calcul du coût » contient des formules : on change les cellules jaunes et tout se recalcule.
source("scripts/00_config.R")
suppressPackageStartupMessages(library(openxlsx))
wb <- createWorkbook()
bleu <- createStyle(fontName = "Arial", fontSize = 10, fontColour = "#FFFFFF", fgFill = BLEU, textDecoration = "bold", halign = "center", valign = "center", wrapText = TRUE)
corps <- createStyle(fontName = "Arial", fontSize = 10, valign = "top")
texte <- createStyle(fontName = "Arial", fontSize = 10, valign = "top", wrapText = TRUE)
gras <- createStyle(fontName = "Arial", fontSize = 10, textDecoration = "bold", fontColour = BLEU)
saisie <- createStyle(fontName = "Arial", fontSize = 10, fgFill = "#FFF2CC", fontColour = "#0000FF", numFmt = "#,##0.00")
calc <- createStyle(fontName = "Arial", fontSize = 10, numFmt = "#,##0.00")
arr <- function(df) { for (j in seq_along(df)) if (is.numeric(df[[j]])) df[[j]] <- round(df[[j]], 4); df }
ajoute <- function(nom, df, largeur = NULL, wrap = FALSE) {
  df <- arr(df)
  addWorksheet(wb, nom, gridLines = FALSE); writeData(wb, nom, df, headerStyle = bleu)
  addStyle(wb, nom, if (wrap) texte else corps, rows = 2:(nrow(df) + 1), cols = seq_len(ncol(df)), gridExpand = TRUE)
  setColWidths(wb, nom, cols = seq_len(ncol(df)), widths = if (is.null(largeur)) "auto" else largeur); freezePane(wb, nom, firstRow = TRUE)
}

lisez <- data.frame(Rubrique = c("Objet", "Programme évalué", "Données", "Licence des données", "Données brutes", "Données nettoyées",
                                 "Méthode", "Calcul du coût", "Limites"),
  Contenu = c("Un programme de développement local a-t-il marché ? Cadre de résultats, effets mesurés avec un groupe témoin tiré au sort, tests multiples et coût (étude de cas).",
              "Programme de développement conduit par les communautés en Sierra Leone, 2005-2009 : environ 4 667 dollars par village, comités de développement, plans de village. 118 villages tirés au sort parmi 236.",
              "Enquêtes de 2005 et 2009 (villages et ménages) et fichier préparé par les auteurs : Casey, Glennerster et Miguel, « Reshaping Institutions », QJE 2012 ; 3ie Dataverse, doi:10.7910/DVN/QXEZBN.",
              "Creative Commons BY-NC-SA 4.0 (attribution, pas d'usage commercial, partage dans les mêmes conditions). Aucune tentative d'identifier des personnes.",
              "Feuille « Données brutes » : colonnes utilisées, valeurs et noms d'origine, jamais modifiées. Une ligne par village et par année (472 lignes).",
              "Feuille « Données nettoyées » : mêmes valeurs, avec l'année, le groupe et des noms de colonnes clairs. Les indicateurs mesurés en 2009 seulement sont vides en 2005.",
              "Comparaison avec le groupe témoin (moindres carrés, effets fixes de circonscription, erreurs robustes). Double différence quand l'indicateur existe en 2005. Indice d'effet moyen par question (méthode des auteurs).",
              "Feuille « Calcul du coût » : cellules jaunes à modifier (frais d'animation, de gestion et de suivi, nombre de villages). Valeur par défaut : budget publié du programme, 1,14 dollar d'animation, de gestion et de suivi par dollar de subvention.",
              "Résultats valables pour des villages semblables (deux districts, après-guerre, 2005-2009). Effets mesurés à la fin du programme, un à deux ans après l'arrivée des fonds. Revenu déclaré peu précis."))
ajoute("Lisez-moi", lisez, c(22, 130), wrap = TRUE)
ajoute("Données brutes", read.csv(file.path(CLEAN, "extrait_brut.csv")))
ajoute("Données nettoyées", read.csv(file.path(CLEAN, "villages_2005_2009.csv"), fileEncoding = "UTF-8", check.names = FALSE))
ajoute("Liste des indicateurs", read.csv(file.path(CLEAN, "indicateurs.csv"), fileEncoding = "UTF-8"), c(10, 16, 12, 100, 9), wrap = TRUE)

# Cadre de résultats et fiches indicateurs
cadre <- read.csv(file.path(TAB, "04_cadre_resultats.csv"), fileEncoding = "UTF-8")
vue <- cadre |> transmute(Niveau = niveau, `Résultat attendu` = resultat, Indicateur = indicateur, `Comment on le mesure` = mesure, Unité = unite,
                          `Départ 2005` = depart_2005, `Témoins 2009` = moyenne_temoin, `Effet du programme` = effet, `Erreur type` = es,
                          `p-valeur` = p, Lecture = lecture, `Cible proposée pour une extension` = cible_proposee)
ajoute("Cadre de résultats", vue, c(18, 26, 34, 42, 18, 11, 11, 11, 10, 10, 20, 26), wrap = TRUE)
addWorksheet(wb, "Fiches indicateurs", gridLines = FALSE)
r <- 1
fr <- function(v, n = 3) format(round(v, n), decimal.mark = ",", nsmall = n)
for (i in seq_len(nrow(cadre))) {
  x <- cadre[i, ]
  writeData(wb, "Fiches indicateurs", paste0("Fiche ", i, ". ", x$indicateur), startRow = r); addStyle(wb, "Fiches indicateurs", gras, rows = r, cols = 1)
  champs <- data.frame(Champ = c("Niveau", "Résultat attendu", "Définition", "Unité", "Source", "Fréquence proposée", "Responsable proposé",
                                 "Valeur de départ (2005, tous villages)", "Valeur des témoins (2009)", "Effet du programme", "Lecture", "Cible proposée pour une extension"),
                       Valeur = c(x$niveau, x$resultat, x$mesure, x$unite, x$source, x$frequence_proposee, x$responsable_propose,
                                  ifelse(is.na(x$depart_2005), "Non mesurée en 2005", fr(x$depart_2005)),
                                  fr(x$moyenne_temoin), paste0(fr(x$effet), " (erreur type ", fr(x$es), ")"), x$lecture, x$cible_proposee))
  writeData(wb, "Fiches indicateurs", champs, startRow = r + 1, colNames = FALSE)
  addStyle(wb, "Fiches indicateurs", texte, rows = (r + 1):(r + nrow(champs)), cols = 1:2, gridExpand = TRUE)
  r <- r + nrow(champs) + 2
}
setColWidths(wb, "Fiches indicateurs", cols = 1:2, widths = c(28, 90))

ajoute("Équilibre 2005", read.csv(file.path(TAB, "02a_equilibre_2005.csv")))
ajoute("Effets par question", read.csv(file.path(TAB, "02b_indices_2009.csv"), fileEncoding = "UTF-8"))
ajoute("Effets avec 2005", read.csv(file.path(TAB, "02c_indices_avec_2005.csv")))
ajoute("Trois méthodes", read.csv(file.path(TAB, "03a_trois_methodes.csv"), fileEncoding = "UTF-8"))
ajoute("Indicateurs un par un", read.csv(file.path(TAB, "03c_indicateurs_un_par_un.csv"), fileEncoding = "UTF-8"))
ajoute("Tests multiples", read.csv(file.path(TAB, "03d_tests_multiples.csv"), fileEncoding = "UTF-8"))

# Calcul du coût, avec formules
cout <- read.csv(file.path(TAB, "03e_cout.csv"))
s <- "Calcul du coût"
addWorksheet(wb, s, gridLines = FALSE)
writeData(wb, s, "Coût d'un équipement de plus en état de marche, et budget d'une extension. Modifier les cellules jaunes.", startRow = 1)
addStyle(wb, s, gras, rows = 1, cols = 1)
lignes <- data.frame(Élément = c("Subvention par village (dollars)", "Frais d'animation et d'encadrement (% de la subvention)",
                                 "Équipements en état de marche en plus par village (effet estimé)", "Ménages par village (moyenne 2005)",
                                 "Coût total par village (dollars)", "Coût par équipement en plus (dollars)", "Coût par ménage (dollars)",
                                 "Nombre de villages de l'extension", "Budget de l'extension (dollars)", "Équipements en plus attendus"),
                     Valeur = c(cout$subvention_par_village, cout$frais_pct, cout$equip_effet, cout$menages_moyens, NA, NA, NA, 100, NA, NA),
                     Source = c("Rapport d'évaluation, section 2 (14 millions de leones)", "Budget publié : animation 589 732 $ et gestion 255 320 $ pour 896 000 $ de subventions (suivi-évaluation non compté). Modifiable",
                                "Ce classeur, feuille « Indicateurs un par un » et calcul 3e", "Données 2005",
                                "= subvention × (1 + frais)", "= coût total ÷ effet", "= coût total ÷ ménages",
                                "Hypothèse à renseigner", "= coût total × villages", "= effet × villages (si les villages sont semblables)"))
writeData(wb, s, lignes, startRow = 3, headerStyle = bleu)
writeFormula(wb, s, "B4*(1+B5/100)", startRow = 8, startCol = 2)
writeFormula(wb, s, "B8/B6", startRow = 9, startCol = 2)
writeFormula(wb, s, "B8/B7", startRow = 10, startCol = 2)
writeFormula(wb, s, "B8*B11", startRow = 12, startCol = 2)
writeFormula(wb, s, "B6*B11", startRow = 13, startCol = 2)
addStyle(wb, s, calc, rows = 4:13, cols = 2, gridExpand = TRUE)
addStyle(wb, s, saisie, rows = c(5, 11), cols = 2, gridExpand = TRUE)
addStyle(wb, s, texte, rows = 4:13, cols = c(1, 3), gridExpand = TRUE)
writeData(wb, s, paste0("Intervalle à 95 % du coût par équipement, animation, gestion et suivi compris : de ", round(cout$cout_complet_bas, -2), " à ",
                        round(cout$cout_complet_haut, -2), " dollars. Tout le coût est compté sur les équipements, alors qu'une partie a financé des formations et des activités économiques : c'est un majorant."),
          startRow = 15)
setColWidths(wb, s, cols = 1:3, widths = c(58, 16, 60))
dir.create("livrables", showWarnings = FALSE)
saveWorkbook(wb, "livrables/Evaluation_programme_developpement_local.xlsx", overwrite = TRUE)
cat("Classeur écrit.\n")
