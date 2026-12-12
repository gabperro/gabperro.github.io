## Charger librairies
library(readr); library(dplyr); library(tidyr); library(ggplot2);

## Créer évènements 
getwd()

evenements <- read_csv("projet_session/data/evenements.csv")
View(evenements)

## Charger données media cloud
media_data <- read_csv("projet_session/data/raw/mediacloud_sans_ctv.csv", show_col_types = FALSE) |> 
  select(lieu, requete, sans_ctv, total_collection) |> 
  pivot_wider(names_from = requete, values_from = sans_ctv)

mesures <- evenements |> 
  left_join(media_data, by = "lieu") |> 
  mutate(cas = coalesce(nom, lieu),
    attention = articles / total_collection * 100, 
    part_pol = art_pol / articles * 100, 
    part_id = art_id / articles * 100)
write_csv(mesures, "projet_session/data/mesures.csv")
## Tester l'hypothèse 1 (morts = + attention) 
cor.test(mesures$morts, mesures$attention, method = "spearman")

# Controler pour morts 
m <- lm(log(attention) ~ log(morts), data = mesures)
mesures$att_control <- residuals(m)

# H2 
cor.test(mesures$part_pol, mesures$att_control, method = "spearman")

# H3

cor.test(mesures$part_id, residuals(m), method = "spearman")
