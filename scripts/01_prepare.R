# Étape 1. Lire les données des auteurs sans les modifier, vérifier leur forme, écrire une version nettoyée.
source("scripts/00_config.R")

d <- lire_analyse()
stopifnot(nrow(d) == 472, sum(d$post == 0) == 236, sum(d$post == 1) == 236,
          sum(d$t == 1 & d$post == 0) == 118)                     # 236 villages, 118 tirés au sort pour le programme
stopifnot(all(table(d$id_vill) == 2))                              # chaque village vu en 2005 et en 2009

L <- listes_auteurs("core")
indicateurs <- unique(unlist(L))
manquants <- setdiff(indicateurs, names(d))
if (length(manquants)) stop("Indicateurs absents : ", paste(manquants, collapse = ", "))

# Questions d'enquête complètes (fichier « Dataset key » des auteurs)
key <- openxlsx::read.xlsx(file.path(REP, "Dataset key.xlsx"), sheet = 1, startRow = 3, colNames = FALSE)
names(key) <- c("ligne", "question", "variable", "hypotheses", "type")
key <- key[!is.na(key$variable), ]
lab <- setNames(attr(d, "var.labels"), names(d))

# Table des indicateurs : question, hypothèse(s), mesuré en 2005 ou non
ind <- bind_rows(lapply(names(L), function(k) {
  if (!length(L[[k]])) return(NULL)
  data.frame(hypothese = paste0("H", sub("^[pe]", "", k)), variable = L[[k]],
             mesure_2005 = substr(k, 1, 1) == "p")
})) %>%
  left_join(key %>% select(variable, question) %>% distinct(variable, .keep_all = TRUE), by = "variable") %>%
  mutate(question = ifelse(is.na(question), unname(lab[variable]), question),
         famille = FAMILLE[hypothese],
         question = gsub("\u2014", " - ", question))  # tiret long des textes d'origine remplacé, pour la lisibilité
write.csv(ind, file.path(CLEAN, "indicateurs.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Extrait brut : colonnes utilisées, valeurs et noms d'origine (rien n'est recodé)
cles <- c("id_vill", "t", "post", "tp", "tothhs", "road", "r_ward", "bombali", "war", "slave", "yrseduc")
brut <- d[, c(cles, indicateurs)]
write.csv(brut, file.path(CLEAN, "extrait_brut.csv"), row.names = FALSE)

# Version nettoyée : noms clairs pour les variables de structure, année, groupe ; indicateurs inchangés
net <- brut %>%
  transmute(village = id_vill, annee = ifelse(post == 1, 2009L, 2005L),
            groupe = ifelse(t == 1, "Programme", "Témoin"), programme = t, apres = post,
            menages = tothhs, distance_route = road, circonscription = r_ward,
            !!!brut[, indicateurs])
write.csv(net, file.path(CLEAN, "villages_2005_2009.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Données manquantes par année : un indicateur mesuré seulement en 2009 est vide en 2005, c'est normal
manq <- data.frame(variable = indicateurs,
                   vides_2005 = sapply(indicateurs, function(v) sum(is.na(d[d$post == 0, v]))),
                   vides_2009 = sapply(indicateurs, function(v) sum(is.na(d[d$post == 1, v]))))
write.csv(manq, file.path(TAB, "01_donnees_manquantes.csv"), row.names = FALSE)
cat("Villages :", length(unique(d$id_vill)), "| indicateurs :", length(indicateurs),
    "| dont mesurés en 2005 :", sum(ind$mesure_2005[!duplicated(ind$variable)]), "\n")
