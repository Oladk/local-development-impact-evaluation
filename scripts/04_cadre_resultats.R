# Étape 4. Cadre de résultats reconstruit et fiches indicateurs.
# Le programme n'a pas publié de cadre de résultats chiffré : celui-ci est reconstruit à partir des 12 questions
# d'évaluation et des données. Deux branches : économique (niveaux 2 et 3) et gouvernance (niveau 4), qui partent toutes deux
# de la mise en place (niveau 1). Les fréquences, responsables et cibles sont des propositions pour une extension, pas des faits.
source("scripts/00_config.R")
un  <- read.csv(file.path(TAB, "03c_indicateurs_un_par_un.csv"), fileEncoding = "UTF-8")
tr  <- read.csv(file.path(TAB, "03a_trois_methodes.csv"), fileEncoding = "UTF-8")
cout <- read.csv(file.path(TAB, "03e_cout.csv"))

cadre <- tribble(
  ~niveau, ~resultat, ~variable, ~indicateur, ~mesure, ~unite, ~source, ~frequence_proposee, ~responsable_propose, ~cible_proposee,
  "1. Mise en place", "Le village s'organise pour décider", "vdc", "Le village a un comité de développement",
    "Oui ou non, depuis 2006", "part des villages", "Questionnaire village", "Chaque trimestre", "Animateur du programme", "Au moins 9 villages sur 10",
  "1. Mise en place", "Le village planifie", "vdp", "Le village a un plan de développement",
    "Plan avec priorités pour les années à venir", "part des villages", "Questionnaire village", "Chaque année", "Animateur du programme", "Au moins 9 villages sur 10",
  "1. Mise en place", "Le village gère l'argent reçu", "bank_acct", "Le village a un compte bancaire",
    "Oui ou non", "part des villages", "Questionnaire village", "Chaque trimestre", "Animateur du programme", "Au moins 8 villages sur 10",
  "2. Produits", "Plus d'équipements utiles", "nb_equip", "Équipements collectifs en état de marche",
    "Nombre sur 12 (école, poste de santé, puits, aire de séchage, grenier, latrine, etc.)", "nombre par village",
    "Visite et constat de l'enquêteur", "Chaque semestre", "Chargé de suivi", "Un équipement de plus par village",
  "2. Produits", "Plus d'équipements utiles", "f_latrine", "Latrine publique en état de marche",
    "Existe et fonctionne", "part des villages", "Visite et constat de l'enquêteur", "Chaque semestre", "Chargé de suivi", "+20 points",
  "2. Produits", "Plus d'équipements utiles", "seedbank", "Banque de semences",
    "Les ménages empruntent des semences et les rendent après récolte", "part des villages", "Questionnaire village", "Chaque année", "Chargé de suivi", "+15 points",
  "3. Effets", "Plus d'activité économique", "tot_goods", "Produits courants vendus au village",
    "Nombre de produits vendus sur une liste de 10 (pain, savon, œufs, etc.)", "nombre sur 10", "Tour du village par le superviseur",
    "Chaque année", "Chargé de suivi", "+0,5 produit",
  "3. Effets", "Des ménages mieux équipés", "assets", "Score de biens des ménages",
    "Indice construit sur les biens possédés (vélo, téléphone, toit, etc.)", "score (0 = moyenne des villages)", "Enquête ménages",
    "Début, milieu, fin", "Équipe d'évaluation", "+0,3 écart-type",
  "3. Effets", "Des revenus plus élevés", "income", "Revenu monétaire déclaré sur un an (milliers de leones)",
    "Somme des trois principales sources de revenu citées", "milliers de leones par an", "Enquête ménages", "Début, milieu, fin", "Équipe d'évaluation", "À fixer après une mesure plus fiable",
  "4. Gouvernance locale", "Le village agit ensemble sans aide", "anycard", "Le village utilise un bon d'achat qui demande sa propre contribution",
    "Mise en situation réelle : 6 bons de matériaux à compléter par le village", "part des villages", "Activité observée par l'équipe",
    "Fin de projet", "Équipe d'évaluation", "À fixer si l'objectif est retenu",
  "4. Gouvernance locale", "Les femmes prennent la parole", "spkr_wmn", "Femmes qui prennent la parole en réunion",
    "Comptées par l'enquêteur pendant une vraie réunion de décision", "nombre par réunion", "Activité observée par l'équipe",
    "Fin de projet", "Équipe d'évaluation", "À fixer si l'objectif est retenu",
  "4. Gouvernance locale", "Plus de confiance envers les élus", "trust_lc", "Fait confiance aux élus locaux",
    "Réponse « je leur fais confiance »", "part des personnes", "Enquête ménages", "Début, milieu, fin", "Équipe d'évaluation", "À fixer si l'objectif est retenu")

# Valeurs : témoins en 2009, effet du programme (comparaison 2009 avec tirage au sort), valeur de départ si mesurée en 2005
eff <- un[, c("variable", "moyenne_temoin", "effet", "es", "p")]
eff <- rbind(eff, data.frame(variable = "nb_equip", moyenne_temoin = cout$equip_temoins, effet = cout$equip_effet,
                             es = cout$equip_es, p = 2 * pnorm(-abs(cout$equip_effet / cout$equip_es))))
cadre <- cadre %>% left_join(eff, by = "variable") %>%
  left_join(tr[, c("variable", "moyenne_prog_2005", "moyenne_tem_2005")], by = "variable") %>%
  mutate(depart_2005 = (moyenne_prog_2005 + moyenne_tem_2005) / 2,
         effet_relatif = ifelse(abs(moyenne_temoin) > 0.5, effet / moyenne_temoin, NA),
         lecture = case_when(p < 0.05 & effet > 0 ~ "Effet positif net",
                             p < 0.05 & effet < 0 ~ "Effet négatif net",
                             TRUE ~ "Pas d'effet mesurable")) %>%
  select(-moyenne_prog_2005, -moyenne_tem_2005)
write.csv(cadre, file.path(TAB, "04_cadre_resultats.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(cadre[, c("niveau", "variable", "moyenne_temoin", "effet", "p", "depart_2005", "lecture")], digits = 2)
