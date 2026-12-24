# Étape 2. Le tirage au sort a-t-il donné deux groupes comparables en 2005 ? Puis l'effet moyen par question.
source("scripts/00_config.R")
d <- lire_analyse()
L <- listes_auteurs("core")

# ---------------------------------------------------------------- 2a. Équilibre de départ (2005)
base <- d[d$post == 0, ]
vars_base <- c("tothhs", "road", "war", "slave", "yrseduc", "vdc", "vis_wdc", "f_dryflr", "f_psch", "assets",
               "petty", "trust_chf", "trust_lc", "osusu", "male_spk_com", "fem_spk_com", "vote_local")
eq <- bind_rows(lapply(vars_base, function(v) {
  # les deux variables du tirage se contrôlent l'une l'autre, comme chez les auteurs
  ctrl <- setdiff(c("tothhs", "road"), v)
  f <- as.formula(paste(v, "~ t +", paste(ctrl, collapse = " + "), "+ factor(r_ward)"))
  r <- mco(f, base)
  cm <- mean(base[[v]][base$t == 0], na.rm = TRUE); sdc <- sd(base[[v]][base$t == 0], na.rm = TRUE)
  data.frame(variable = v, moyenne_temoin = cm, ecart = r$effet, es = r$es, p = r$p, n = r$n,
             ecart_standardise = r$effet / sdc)
}))
write.csv(eq, file.path(TAB, "02a_equilibre_2005.csv"), row.names = FALSE)
cat("Équilibre 2005 : plus petite p-valeur", round(min(eq$p), 3), "sur", nrow(eq), "caractéristiques\n")

# ---------------------------------------------------------------- 2b. Indice d'effet moyen, données 2009 (méthode des auteurs)
# Chaque indicateur est centré-réduit avec la moyenne et l'écart-type des villages témoins, puis on fait la moyenne
# des indicateurs d'une même question (Kling, Liebman et Katz 2007). Un vide est remplacé par la moyenne de son groupe.
fin <- d[d$post == 1, ]
std_fin <- function(v) {
  z <- (fin[[v]] - mean(fin[[v]][fin$t == 0], na.rm = TRUE)) / sd(fin[[v]][fin$t == 0], na.rm = TRUE)
  z[is.na(z) & fin$t == 1] <- mean(z[fin$t == 1], na.rm = TRUE)
  z[is.na(z) & fin$t == 0] <- 0
  z
}
indice <- function(vars) rowMeans(sapply(vars, std_fin))
spec <- "~ t + tothhs + road + factor(r_ward)"
res <- bind_rows(lapply(1:12, function(h) {
  vars <- c(L[[paste0("p", h)]], L[[paste0("e", h)]])
  fin$z <- indice(vars)
  cbind(hypothese = paste0("H", h), nb_indicateurs = length(vars), mco(as.formula(paste("z", spec)), fin))
}))
famA <- unique(unlist(L[c("p1", "e1", "p2", "e2", "p3", "e3")]))
famB <- unique(unlist(L[paste0(rep(c("p", "e"), 9), rep(4:12, each = 2))]))
for (fa in list(list("Famille A", famA), list("Famille B", famB))) {
  fin$z <- indice(fa[[2]])
  res <- bind_rows(res, cbind(hypothese = fa[[1]], nb_indicateurs = length(fa[[2]]), mco(as.formula(paste("z", spec)), fin)))
}
res$libelle <- c(HYPOTHESES, "Équipements et économie (H1 à H3)", "Institutions et comportements (H4 à H12)")[match(res$hypothese, c(names(HYPOTHESES), "Famille A", "Famille B"))]
res$famille <- ifelse(res$hypothese %in% names(FAMILLE), FAMILLE[res$hypothese], NA)

# Valeurs publiées (article, tableau II, colonne 1) : servent à vérifier que l'on retrouve les résultats
publie <- c(H1 = .703, H2 = .204, H3 = .376, H4 = .012, H5 = .002, H6 = .056, H7 = .042, H8 = .028,
            H9 = .038, H10 = .090, H11 = .010, H12 = .041, "Famille A" = .298, "Famille B" = .028)
res$publie <- publie[res$hypothese]
res$ecart_publie <- round(res$effet - res$publie, 3)
# Douze questions testées en même temps : p-valeurs corrigées (Benjamini et Hochberg) sur les 12 questions
h12 <- res$hypothese %in% names(HYPOTHESES)
res$p_corrige <- NA
res$p_corrige[h12] <- p.adjust(res$p[h12], "BH")

# Sensibilité de l'indice économique : sans le compte bancaire et les formations, apportés par le programme lui-même
h3_sans <- function(retires) {
  fin$z <- indice(setdiff(c(L$p3, L$e3), retires))
  mco(as.formula(paste("z", spec)), fin)
}
sensib <- rbind(cbind(version = "complet", h3_sans(character(0))),
                cbind(version = "sans_compte", h3_sans("bank_acct")),
                cbind(version = "sans_compte_ni_formations", h3_sans(c("bank_acct", "training"))))
write.csv(sensib, file.path(TAB, "02d_economie_sensibilite.csv"), row.names = FALSE)

# ---------------------------------------------------------------- 2c. Même indice avec les données de 2005 quand elles existent
# Pour un indicateur mesuré deux fois, l'effet est une double différence (évolution du groupe programme moins
# évolution du groupe témoin) ; pour un indicateur mesuré en 2009 seulement, c'est la comparaison de 2009.
# L'indice est la moyenne de ces effets ; l'erreur type tient compte des deux mesures d'un même village.
std_tout <- function(v) (d[[v]] - mean(d[[v]][d$t == 0], na.rm = TRUE)) / sd(d[[v]][d$t == 0], na.rm = TRUE)
indice_panel <- function(pv, ev) {
  longs <- bind_rows(
    lapply(pv, function(v) data.frame(eq = v, y = std_tout(v), d[, c("id_vill", "t", "post", "tp", "tothhs", "road", "r_ward")], cible = "tp")),
    lapply(ev, function(v) data.frame(eq = v, y = std_tout(v), d[, c("id_vill", "t", "post", "tp", "tothhs", "road", "r_ward")], cible = "t")))
  longs <- longs[!is.na(longs$y), ]
  longs$eq <- factor(longs$eq, levels = c(pv, ev))
  # une équation par indicateur, estimées ensemble pour obtenir l'erreur type de leur moyenne
  X <- lapply(levels(longs$eq), function(v) {
    s <- longs$eq == v
    base <- if (v %in% pv) model.matrix(~ t + post + tp + tothhs + road + factor(r_ward), longs) else model.matrix(~ t + tothhs + road + factor(r_ward), longs)
    base[!s, ] <- 0
    colnames(base) <- paste0(v, ":", colnames(base))
    base
  })
  X <- do.call(cbind, X)
  X <- X[, colSums(abs(X)) > 0, drop = FALSE]
  m <- lm.fit(X, longs$y)
  keep <- !is.na(m$coefficients)
  X <- X[, keep, drop = FALSE]
  m <- lm(longs$y ~ X - 1)
  V <- vcovCL(m, cluster = longs$id_vill, type = "HC1")
  noms <- sub("^X", "", names(coef(m)))
  a <- as.numeric(noms %in% c(paste0(pv, ":tp"), paste0(ev, ":t"))) / length(c(pv, ev))
  b <- sum(a * coef(m)); se <- sqrt(as.numeric(t(a) %*% V %*% a))
  data.frame(effet = b, es = se, p = 2 * pnorm(-abs(b / se)))
}
pan <- bind_rows(lapply(1:12, function(h) cbind(hypothese = paste0("H", h), indice_panel(L[[paste0("p", h)]], L[[paste0("e", h)]]))))
pan$publie <- c(.688, .179, .362, .038, .002, .051, .047, .030, .028, .084, .027, .040)
pan$ecart_publie <- round(pan$effet - pan$publie, 3)

write.csv(res, file.path(TAB, "02b_indices_2009.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(pan, file.path(TAB, "02c_indices_avec_2005.csv"), row.names = FALSE)
print(res[, c("hypothese", "nb_indicateurs", "effet", "es", "p", "publie", "ecart_publie")], digits = 3)
print(pan, digits = 3)
