# Réglages communs aux scripts R. Lancer depuis la racine du dépôt : Rscript scripts/01_prepare.R
lib <- Sys.getenv("R_LIB_OSAW", unset = "")
if (nzchar(lib)) .libPaths(c(lib, .libPaths()))
suppressPackageStartupMessages({
  library(dplyr); library(tidyr); library(sandwich); library(lmtest)
})
RAW   <- "data/raw"
REP   <- file.path(RAW, "replication", "Replication Files")
CLEAN <- "data/clean"
TAB   <- "tables"
FIG   <- "figures"
for (d in c(CLEAN, TAB, FIG)) dir.create(d, showWarnings = FALSE, recursive = TRUE)

# Couleurs validées : bleu marine comme base, rouge seulement pour un vrai problème, vert pour un vrai point fort
BLEU <- "#1F4E79"; ROUGE <- "#C0392B"; VERT <- "#2E7D4F"; GRIS <- "#9AA5B1"; CLAIR <- "#AFC4DA"

# Montant versé à chaque village du programme (rapport d'évaluation, section 2 : 14 millions de leones, 4 667 dollars)
SUBVENTION_USD <- 4667

# Les 12 questions d'évaluation : 11 écrites avant l'analyse (plan des auteurs), la mise en place (H1) ajoutée à la rédaction
HYPOTHESES <- c(
  H1  = "Le programme est bien mis en place",
  H2  = "Plus d'équipements collectifs en état de marche",
  H3  = "Meilleure situation économique des ménages",
  H4  = "Plus d'action collective",
  H5  = "Plus d'inclusion des femmes, des jeunes et des pauvres",
  H6  = "Moins de poids des chefs traditionnels",
  H7  = "Plus de confiance",
  H8  = "Plus de groupes et de réseaux",
  H9  = "Plus d'information sur la gestion locale",
  H10 = "Plus de participation à la vie publique locale",
  H11 = "Moins de conflits et de délits",
  H12 = "Attitudes plus ouvertes (femmes, étrangers, corruption)")
FAMILLE <- c(H1 = "A", H2 = "A", H3 = "A", H4 = "B", H5 = "B", H6 = "B", H7 = "B", H8 = "B",
             H9 = "B", H10 = "B", H11 = "B", H12 = "B")

# Lit le fichier de données préparé pour l'analyse par les auteurs (format Stata)
lire_analyse <- function() foreign::read.dta(file.path(REP, "gbf_analysis.dta"), convert.factors = FALSE)

# Listes d'indicateurs par question, lues telles quelles dans le programme des auteurs (gbf_replication.do).
# p_ : indicateur mesuré en 2005 et en 2009 ; e_ : mesuré en 2009 seulement.
listes_auteurs <- function(genre = "core") {
  do <- readLines(file.path(REP, "gbf_replication.do"), warn = FALSE, encoding = "latin1")
  out <- list()
  for (h in 1:12) for (v in c("p", "e")) {
    l <- grep(sprintf("^\\s*local %s_me_%svars_%d \"", v, genre, h), do, value = TRUE)
    # texte entre le premier guillemet et le guillemet (ou le point-virgule) qui ferme la liste
    texte <- sub("[\";].*$", "", sub("^[^\"]*\"", "", l[1]))
    out[[sprintf("%s%d", v, h)]] <- if (length(l)) strsplit(trimws(texte), "\\s+")[[1]] else character(0)
  }
  out
}

# Régression par moindres carrés avec erreurs robustes (HC1, comme « robust » dans Stata) ou groupées par village
mco <- function(formule, data, cluster = NULL, terme = "t") {
  m <- lm(formule, data = data)
  # cluster : nom de la colonne qui regroupe les observations (le village quand il est vu deux fois)
  V <- if (is.null(cluster)) vcovHC(m, type = "HC1") else
    vcovCL(m, cluster = data[rownames(model.frame(m)), cluster], type = "HC1")
  b <- coef(m)[terme]; se <- sqrt(V[terme, terme])
  data.frame(effet = unname(b), es = unname(se), p = 2 * pnorm(-abs(b / se)), n = nobs(m))
}
