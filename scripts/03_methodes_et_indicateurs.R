# Étape 3. Trois façons de mesurer l'effet, le piège des tests multiples, et le coût.
source("scripts/00_config.R")
d <- lire_analyse()
L <- listes_auteurs("core")
ind <- read.csv(file.path(CLEAN, "indicateurs.csv"), fileEncoding = "UTF-8")

# Libellés français des indicateurs montrés dans les livrables
FR <- c(vdc = "Le village a un comité de développement", proposal = "Projet présenté à un financeur extérieur",
        f_psch = "École primaire en état de marche", f_dryflr = "Aire de séchage en état de marche",
        f_grnstr = "Grenier collectif en état de marche", petty = "Petit commerce vu dans le village",
        assets = "Score de biens des ménages", meet_com = "A assisté à une réunion du village",
        trust_lc = "Fait confiance aux élus locaux", osusu = "Membre d'une tontine")

# ---------------------------------------------------------------- 3a. Trois méthodes sur les indicateurs mesurés en 2005 et 2009
pv <- unique(ind$variable[ind$mesure_2005])
trois <- bind_rows(lapply(pv, function(v) {
  dd <- d[!is.na(d[[v]]), ]
  # 1. Avant-après : villages du programme seulement, 2009 moins 2005
  a <- mco(as.formula(paste(v, "~ post")), dd[dd$t == 1, ], cluster = "id_vill", terme = "post")
  # même calcul chez les témoins : ce qui aurait changé de toute façon
  tc <- mco(as.formula(paste(v, "~ post")), dd[dd$t == 0, ], cluster = "id_vill", terme = "post")
  # 2. Comparaison en 2009 seulement, programme contre témoins (méthode principale des auteurs)
  c2 <- mco(as.formula(paste(v, "~ t + tothhs + road + factor(r_ward)")), dd[dd$post == 1, ])
  # 3. Double différence : évolution du programme moins évolution des témoins
  dd3 <- mco(as.formula(paste(v, "~ t + post + tp + tothhs + road + factor(r_ward)")), dd, cluster = "id_vill", terme = "tp")
  sdc <- sd(dd[[v]][dd$t == 0 & dd$post == 1])
  data.frame(variable = v, hypothese = ind$hypothese[match(v, ind$variable)],
             moyenne_prog_2005 = mean(dd[[v]][dd$t == 1 & dd$post == 0]), moyenne_prog_2009 = mean(dd[[v]][dd$t == 1 & dd$post == 1]),
             moyenne_tem_2005 = mean(dd[[v]][dd$t == 0 & dd$post == 0]), moyenne_tem_2009 = mean(dd[[v]][dd$t == 0 & dd$post == 1]),
             avant_apres = a$effet, avant_apres_es = a$es, evolution_temoins = tc$effet,
             comparaison_2009 = c2$effet, comparaison_2009_es = c2$es, comparaison_2009_p = c2$p,
             double_difference = dd3$effet, double_difference_es = dd3$es, double_difference_p = dd3$p,
             ecart_type_temoins = sdc)
}))
trois$libelle <- ifelse(trois$variable %in% names(FR), FR[trois$variable], NA)
write.csv(trois, file.path(TAB, "03a_trois_methodes.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# Combien de fois l'avant-après se trompe-t-il de plus de 5 points (indicateurs en part de villages ou de personnes) ?
parts <- trois[!(trois$variable %in% c("assets", "quintile", "tot_sources", "dues", "trust_lc_chf")), ]
resume <- data.frame(
  nb_indicateurs = nrow(parts),
  ecart_moyen_avant_apres = mean(abs(parts$avant_apres - parts$double_difference)),
  ecart_moyen_2009 = mean(abs(parts$comparaison_2009 - parts$double_difference)),
  comparaison_2009_signif = sum(parts$comparaison_2009_p < 0.05),
  avant_apres_signif = sum(abs(parts$avant_apres / parts$avant_apres_es) > 1.96),
  double_diff_signif = sum(parts$double_difference_p < 0.05),
  meme_signe_2009_dd = mean(sign(parts$comparaison_2009) == sign(parts$double_difference)))
write.csv(resume, file.path(TAB, "03b_resume_methodes.csv"), row.names = FALSE)
print(resume, digits = 3)

# ---------------------------------------------------------------- 3c. Tous les indicateurs un par un (2009) et tests multiples
fin <- d[d$post == 1, ]
un <- bind_rows(lapply(unique(ind$variable), function(v) {
  r <- mco(as.formula(paste(v, "~ t + tothhs + road + factor(r_ward)")), fin[!is.na(fin[[v]]), ])
  cbind(variable = v, moyenne_temoin = mean(fin[[v]][fin$t == 0], na.rm = TRUE), r)
}))
un <- un %>% left_join(ind %>% group_by(variable) %>% summarise(hypotheses = paste(unique(hypothese), collapse = ", "),
                                                               famille = paste(sort(unique(famille)), collapse = "+"),
                                                               question = first(question)), by = "variable")
# Correction de Benjamini et Hochberg : limite la part de fausses découvertes parmi les résultats retenus
# Un indicateur rattaché aux deux familles (par exemple le comité de développement) compte dans chacune.
un$p_corrige_A <- NA; un$p_corrige_B <- NA
a <- grepl("A", un$famille); b <- grepl("B", un$famille)
un$p_corrige_A[a] <- p.adjust(un$p[a], "BH")
un$p_corrige_B[b] <- p.adjust(un$p[b], "BH")
write.csv(un, file.path(TAB, "03c_indicateurs_un_par_un.csv"), row.names = FALSE, fileEncoding = "UTF-8")
tm <- bind_rows(
  data.frame(famille = "A : équipements et économie", nb_tests = sum(a), signif_5pc = sum(un$p[a] < 0.05),
             signif_apres_correction = sum(un$p_corrige_A[a] < 0.05)),
  data.frame(famille = "B : institutions et comportements", nb_tests = sum(b), signif_5pc = sum(un$p[b] < 0.05),
             signif_apres_correction = sum(un$p_corrige_B[b] < 0.05)))
tm$attendus_par_hasard <- 0.05 * tm$nb_tests
print(un[b & un$p_corrige_B < 0.05, c("variable", "effet", "p", "p_corrige_B", "question")])
write.csv(tm, file.path(TAB, "03d_tests_multiples.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(tm)

# ---------------------------------------------------------------- 3e. Coût : combien pour un équipement de plus en état de marche ?
eq_vars <- c("f_psch", "f_phu", "f_well", "f_dryflr", "f_grnstr", "f_comcntr", "f_barrie", "f_palava", "f_market",
             "f_latrine", "func_tba", "func_sports")
fin$nb_equip <- rowSums(fin[, eq_vars], na.rm = TRUE)
r_eq <- mco(nb_equip ~ t + tothhs + road + factor(r_ward), fin)
ic <- r_eq$effet + c(-1.96, 1.96) * r_eq$es
# Budget publié (article, section II ; rapport 3ie) : subventions 896 000 $ (47 %), animation et renforcement des capacités
# 589 732 $ (30 %), gestion et imprévus 255 320 $ (14 %), suivi-évaluation 177 300 $ (9 %).
# Les subventions de 896 000 $ couvrent villages et circonscriptions : les frais sont répartis au prorata, soit 1,14 $ par dollar.
FRAIS <- (589732 + 255320 + 177300) / 896000  # animation, gestion et suivi-évaluation, par dollar de subvention
cout <- data.frame(
  subvention_par_village = SUBVENTION_USD,
  menages_moyens = mean(d$tothhs[d$post == 0]),
  subvention_par_menage = SUBVENTION_USD / mean(d$tothhs[d$post == 0]),
  equip_temoins = mean(fin$nb_equip[fin$t == 0]), equip_effet = r_eq$effet, equip_es = r_eq$es,
  cout_par_equipement = SUBVENTION_USD / r_eq$effet,
  cout_par_equipement_bas = SUBVENTION_USD / ic[2], cout_par_equipement_haut = SUBVENTION_USD / ic[1],
  frais_pct = 100 * FRAIS, cout_complet_par_village = SUBVENTION_USD * (1 + FRAIS),
  cout_complet_par_equipement = SUBVENTION_USD * (1 + FRAIS) / r_eq$effet,
  cout_complet_bas = SUBVENTION_USD * (1 + FRAIS) / ic[2], cout_complet_haut = SUBVENTION_USD * (1 + FRAIS) / ic[1])
write.csv(cout, file.path(TAB, "03e_cout.csv"), row.names = FALSE)
print(cout, digits = 4)
print(trois[!is.na(trois$libelle), c("variable", "avant_apres", "evolution_temoins", "comparaison_2009", "double_difference", "double_difference_p")], digits = 2)
