# Étape 5. Les figures. Style : bleu marine en base, rouge seulement pour un vrai problème, vert pour un vrai point fort,
# pas de quadrillage, titre qui dit le message. Les nombres des titres viennent des tableaux.
source("scripts/00_config.R")
suppressPackageStartupMessages(library(ggplot2))
dec <- function(x, n = 1) format(round(x, n), nsmall = n, decimal.mark = ",", big.mark = "\u00a0")
theme_etude <- theme_minimal(base_size = 11, base_family = "sans") +
  theme(panel.grid = element_blank(), axis.line = element_line(colour = GRIS, linewidth = 0.3), axis.ticks = element_line(colour = GRIS, linewidth = 0.3),
        plot.title = element_text(face = "bold", colour = BLEU, size = 12.5, hjust = 0), plot.title.position = "plot",
        plot.subtitle = element_text(colour = "#555555", size = 9.5), plot.caption = element_text(colour = "#666666", size = 8, hjust = 0),
        plot.caption.position = "plot", axis.title = element_text(colour = "#444444", size = 9.5), legend.position = "top",
        legend.title = element_blank(), plot.margin = margin(10, 14, 8, 10), strip.text = element_text(face = "bold", colour = BLEU))
cut <- function(x, w = 105) paste(strwrap(x, w), collapse = "\n")
# Chaque figure est aussi enregistrée sans titre ni source dans figures/sans_titre/, pour le support de présentation
# (la diapositive porte déjà le titre et la source).
dir.create(file.path(FIG, "sans_titre"), showWarnings = FALSE)
sauve <- function(g, nom, h = 4.4) {
  g1 <- g + labs(title = cut(g$labels$title, 72), subtitle = cut(g$labels$subtitle, 120), caption = cut(g$labels$caption, 135))
  ggsave(file.path(FIG, nom), g1, width = 8, height = h + 0.25, dpi = 200, bg = "white")
  g2 <- g + labs(title = NULL, subtitle = NULL, caption = NULL)
  ggsave(file.path(FIG, "sans_titre", nom), g2, width = 8, height = h - 0.6, dpi = 200, bg = "white")
}
SRC <- "Source : enquêtes de 2005 et 2009 dans 236 villages (Casey, Glennerster et Miguel, 3ie Dataverse) ; calculs de l'auteur."

# 1. Effet par question d'évaluation
res <- read.csv(file.path(TAB, "02b_indices_2009.csv"), fileEncoding = "UTF-8")
h <- res |> filter(hypothese %in% names(HYPOTHESES)) |>
  mutate(lab = paste0(hypothese, ". ", libelle), lab = factor(lab, levels = rev(lab)),
         statut = ifelse(p_corrige < 0.05 & effet > 0, "Effet net, même après correction", "Pas d'effet net"),
         bas = effet - 1.96 * es, haut = effet + 1.96 * es)
fa <- res |> filter(hypothese == "Famille A"); fb <- res |> filter(hypothese == "Famille B")
g1 <- ggplot(h, aes(effet, lab, colour = statut)) + geom_vline(xintercept = 0, colour = GRIS, linewidth = 0.4) +
  geom_errorbarh(aes(xmin = bas, xmax = haut), height = 0, linewidth = 0.8) + geom_point(size = 2.6) +
  geom_text(aes(x = haut + 0.015, label = dec(effet, 2)), hjust = 0, size = 3, show.legend = FALSE) +
  scale_colour_manual(values = c("Effet net, même après correction" = VERT, "Pas d'effet net" = BLEU)) +
  scale_x_continuous(breaks = seq(0, 0.8, 0.2), labels = function(x) dec(x, 1), expand = expansion(mult = c(0.03, 0.12))) +
  labs(title = paste0("Le programme a produit des équipements (", dec(h$effet[h$hypothese == "H2"], 2), " écart-type) et de l'activité économique (",
                      dec(h$effet[h$hypothese == "H3"], 2), "), sans changer le fonctionnement des villages (", dec(fb$effet, 2), ")"),
       subtitle = "Effet moyen par question, en écarts-types des villages témoins, avec intervalle de confiance à 95 %. Données de 2009, 236 villages.",
       x = "Effet du programme (écarts-types)", y = NULL,
       caption = paste(SRC, "Vert : effet net même après correction pour les 12 questions testées ensemble (Benjamini et Hochberg).")) + theme_etude
sauve(g1, "01_effets_par_question.png", 5.0)

# 2. Trois méthodes sur six indicateurs
tr <- read.csv(file.path(TAB, "03a_trois_methodes.csv"), fileEncoding = "UTF-8")
choix <- c("vdc", "f_dryflr", "f_psch", "petty", "trust_lc", "osusu")
m3 <- tr |> filter(variable %in% choix) |>
  select(libelle, avant_apres, comparaison_2009, double_difference) |>
  pivot_longer(-libelle, names_to = "methode", values_to = "effet") |>
  mutate(effet = 100 * effet,
         methode = factor(methode, levels = c("avant_apres", "comparaison_2009", "double_difference"),
                          labels = c("Avant-après (programme seul)", "Comparaison en 2009", "Double différence")),
         libelle = factor(libelle, levels = rev(tr$libelle[match(choix, tr$variable)])))
tl <- tr |> filter(variable == "trust_lc")
g2 <- ggplot(m3, aes(effet, libelle, colour = methode)) + geom_vline(xintercept = 0, colour = GRIS, linewidth = 0.4) +
  geom_point(size = 2.8, position = position_dodge(width = 0.6)) +
  scale_colour_manual(values = c(ROUGE, CLAIR, BLEU)) + guides(colour = guide_legend(nrow = 1)) +
  labs(title = paste0("L'avant-après se trompe : il attribue au programme une baisse de ", dec(-100 * tl$avant_apres, 0), " points de la confiance envers les élus, alors qu'elle a baissé partout"),
       subtitle = "Effet estimé, en points de pourcentage, selon la méthode. Indicateurs mesurés en 2005 et en 2009.",
       x = "Effet estimé (points de pourcentage)", y = NULL, caption = SRC) + theme_etude
sauve(g2, "02_trois_methodes.png", 4.8)

# 3. Évolutions 2005-2009 de deux indicateurs
ev <- tr |> filter(variable %in% c("vdc", "trust_lc")) |>
  select(libelle, moyenne_prog_2005, moyenne_prog_2009, moyenne_tem_2005, moyenne_tem_2009) |>
  pivot_longer(-libelle, names_to = "k", values_to = "v") |>
  mutate(groupe = ifelse(grepl("prog", k), "Villages du programme", "Villages témoins"), annee = as.integer(sub(".*_", "", k)), v = 100 * v)
g3 <- ggplot(ev, aes(annee, v, colour = groupe)) + geom_line(linewidth = 1.1) + geom_point(size = 2.4) +
  geom_text(aes(label = dec(v, 0), vjust = ifelse(groupe == "Villages du programme", -0.9, 1.9)), size = 3, show.legend = FALSE) +
  facet_wrap(~libelle) + scale_x_continuous(breaks = c(2005, 2009), limits = c(2004.5, 2009.5)) +
  scale_y_continuous(limits = c(0, 100)) + scale_colour_manual(values = c("Villages du programme" = BLEU, "Villages témoins" = GRIS)) +
  labs(title = "Ce que montre le groupe témoin : le comité de développement est un vrai effet, la baisse de confiance est générale",
       subtitle = "Part des villages ou des personnes, en %, en 2005 et en 2009.", x = NULL, y = "%", caption = SRC) + theme_etude
sauve(g3, "03_evolutions_2005_2009.png", 4.2)

# 4. Tests multiples
tm <- read.csv(file.path(TAB, "03d_tests_multiples.csv"), fileEncoding = "UTF-8")
t4 <- tm |> select(famille, signif_5pc, attendus_par_hasard, signif_apres_correction) |>
  pivot_longer(-famille, names_to = "k", values_to = "n") |>
  mutate(k = factor(k, levels = c("signif_5pc", "attendus_par_hasard", "signif_apres_correction"),
                    labels = c("Significatifs\nà 5 %", "Attendus par\nsimple hasard", "Restent après\ncorrection")),
         couleur = ifelse(grepl("^Restent", k) & grepl("^A", famille), "vert", ifelse(grepl("^Attendus", k), "gris", "bleu")))
b <- tm[grepl("^B", tm$famille), ]
g4 <- ggplot(t4, aes(k, n, fill = couleur)) + geom_col(width = 0.65) + facet_wrap(~famille) +
  geom_text(aes(label = sapply(n, function(x) dec(x, ifelse(x %% 1 == 0, 0, 1)))), vjust = -0.4, size = 3.2, colour = "#444444") +
  scale_fill_manual(values = c(vert = VERT, gris = GRIS, bleu = BLEU), guide = "none") + scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(title = paste0("Sur ", b$nb_tests, " indicateurs d'institutions, ", b$signif_5pc, " semblent bouger, ", dec(b$attendus_par_hasard, 0),
                      " le feraient par hasard, et ", b$signif_apres_correction, " seulement résistent à la correction"),
       subtitle = "Nombre d'indicateurs dont l'effet est significatif, données de 2009. Correction de Benjamini et Hochberg dans chaque famille.",
       x = NULL, y = "Nombre d'indicateurs",
       caption = paste(SRC, "Les 3 qui résistent sont liés directement aux projets financés : comité, plan de développement, champ collectif.")) +
  theme_etude + theme(axis.text.x = element_text(size = 9))
sauve(g4, "04_tests_multiples.png", 4.4)

# 5. Équilibre de départ
eq <- read.csv(file.path(TAB, "02a_equilibre_2005.csv"))
noms <- c(tothhs = "Ménages par village", road = "Distance à la route", war = "Exposition à la guerre", slave = "Passé d'esclavage domestique",
          yrseduc = "Années d'études", vdc = "Comité de développement", vis_wdc = "Visite du comité de circonscription",
          f_dryflr = "Aire de séchage", f_psch = "École primaire", assets = "Score de biens", petty = "Petit commerce",
          trust_chf = "Confiance envers les chefs", trust_lc = "Confiance envers les élus", osusu = "Membre d'une tontine",
          male_spk_com = "Hommes qui parlent en réunion", fem_spk_com = "Femmes qui parlent en réunion", vote_local = "Vote aux élections locales")
eq$nom <- factor(noms[eq$variable], levels = rev(noms[eq$variable]))
g5 <- ggplot(eq, aes(ecart_standardise, nom)) + annotate("rect", xmin = -0.2, xmax = 0.2, ymin = -Inf, ymax = Inf, fill = "#EEF2F6") +
  geom_vline(xintercept = 0, colour = GRIS, linewidth = 0.4) + geom_point(size = 2.4, colour = BLEU) +
  scale_x_continuous(limits = c(-0.4, 0.4), labels = function(x) dec(x, 1)) +
  labs(title = paste0("En 2005, les deux groupes se ressemblaient : aucun écart significatif sur ", nrow(eq), " caractéristiques"),
       subtitle = "Écart programme moins témoins en 2005, en écarts-types. Zone grisée : écart de moins de 0,2 écart-type, jugé faible.",
       x = "Écart standardisé", y = NULL, caption = paste0(SRC, " Plus petite p-valeur : ", dec(min(eq$p), 2), ".")) + theme_etude
sauve(g5, "05_equilibre_2005.png", 4.8)

# 6. Équipements en état de marche
cout <- read.csv(file.path(TAB, "03e_cout.csv"))
e6 <- data.frame(groupe = factor(c("Villages témoins", "Villages du programme"), levels = c("Villages témoins", "Villages du programme")),
                 v = c(cout$equip_temoins, cout$equip_temoins + cout$equip_effet))
g6 <- ggplot(e6, aes(groupe, v, fill = groupe)) + geom_col(width = 0.55) +
  geom_text(aes(label = dec(v, 1)), vjust = -0.4, size = 3.6, colour = "#444444") +
  scale_fill_manual(values = c(GRIS, BLEU), guide = "none") + scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(title = paste0("Un équipement de plus en état de marche par village : environ ", dec(round(cout$cout_par_equipement, -2), 0),
                      " dollars de subvention, ", dec(round(cout$cout_complet_par_equipement, -2), 0), " avec l'animation, la gestion et le suivi"),
       subtitle = "Nombre moyen d'équipements collectifs en état de marche sur 12, en 2009 (école, poste de santé, puits, aire de séchage, latrine...).",
       x = NULL, y = "Équipements en état de marche",
       caption = paste(SRC, "Valeur du programme : témoins plus effet estimé avec le tirage au sort. Subvention : 4 667 dollars par village ; animation, gestion et suivi : 1,14 dollar par dollar de subvention (budget publié).")) + theme_etude
sauve(g6, "06_equipements.png", 4.0)
cat("Figures écrites.\n")
