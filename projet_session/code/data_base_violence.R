# Création de la base de données 
## Charger les librairies 
library(rvest)
library(httr)
library(purrr)
library(dplyr)
library(stringr)
library(lubridate)
## Créer lecture slow
slow_read <- slowly(~ read_html(GET(.x, user_agent("POL-6078 (gabriel.perreault.4@ulaval.ca"))), rate = rate_delay(3)
)
## Scrape fusillades (shootings)
page_shootings <- slow_read("https://en.wikipedia.org/wiki/List_of_mass_shootings_in_Canada")

tableau_shootings <- page_shootings |> html_elements("table.wikitable") |> html_table()
### Listes -> liste
shootings <- tableau_shootings |>
  map(~ mutate(.x, across(everything(), as.character))) |>
  bind_rows() 
length(tableau_shootings)
names(tableau_shootings[[1]])
names(shootings)
### Nettoyer les noms 
shootings <- shootings |> transmute(
  nom = NA_character_, 
  date_txt = Date,
  lieu = Location,
  morts = as.numeric(str_extract(Dead, "\\d+")), 
  blesses = as.numeric(str_extract(Injured,"\\d+")),
  total = as.numeric(Total), 
  source = "shootings"
)
names(shootings)
### Nettoyer dates 
nettoyer_dates <- function(x) {
  x <- str_remove_all(x, "\\[.*?\\]")
  x <- str_remove_all(x, ",")
  mois_jour <- str_extract(x, "[A-Z][a-z]+ \\d{1,2}")
  annee <- str_extract(x, "\\d{4}")
mdy(paste(mois_jour,annee))}
shootings <- shootings |> mutate(date = nettoyer_dates(date_txt))
View(shootings)
### Checker erreur parsing 
shootings |> filter(is.na(date))
## Scrape massacres 
page_massacre <- slow_read("https://en.wikipedia.org/wiki/List_of_massacres_in_Canada")
tableau_massacre <- page_massacre |> html_elements("table.wikitable") |> html_table()
### Listes -> liste
massacres <- tableau_massacre |> 
  map(~mutate(.x, across(everything(), as.character))) |>
  bind_rows()
length(tableau_massacre)
names(tableau_massacre[[1]])
names(massacres)
### Fix les chiffres 
massacres <- massacres |> mutate(
  # Enlever les notes [1], puis séparer Dead / Injured / Captives
  chiffres = str_split(str_remove_all(`Dead/Injured/ Captives`, "\\[.*?\\]"), "/"),
  # Premier nombre de chaque partie (borne basse si intervalle "24–250")
  morts = map_dbl(chiffres, ~ as.numeric(str_extract(.x[1], "\\d+"))),
  blesses = map_dbl(chiffres, ~ as.numeric(str_extract(.x[2], "\\d+")))
)
names(massacres)
### Nettoyer les noms
massacres <- massacres |> transmute(
  nom = Name, 
  date_txt = Date, 
  lieu = Location,
  morts = morts, 
  blesses = blesses, 
  methode = `Mechanism of injury`,
)
### Ajouter colonne "source"
massacres <- massacres |> mutate(source = "liste_massacres")
### Nettoyer les dates 
massacres <- massacres |> mutate(date = nettoyer_dates(date_txt))
View(massacres)
### Checker erreurs 
massacres |> filter(is.na(date))

## Combiner les deux tableaux 
### Noms
names(massacres)
names(shootings)
### Enlever colonnes 
massacres <- massacres |> select(-methode)
### Ajouter colonne totale massacres 
massacres <- massacres |> mutate(total = morts + blesses)
View(massacres)

### Combiner
evenements <- bind_rows(massacres, shootings)
View(evenements)

## Enlever les doublons 
evenements <- evenements |>
  group_by(date) |>
  arrange(!str_detect(source, "massacre"), .by_group = TRUE) |>
  slice(1) |>
  ungroup()

evenements |> count(date) |> filter(n > 1)

## Filtrer selon les annees du GDELT
evenements_post2017 <- evenements |> 
  filter(date > ymd("2017-01-01"))
## Filtrer selon le mass killing threshold (>=4)
evenements_post2017 <- evenements_post2017 |> 
  filter(morts >= 4)

evenements_post2017
### Enlever cas où sans auteur < 4 morts
exclude <- as.Date(c(
  "2017-01-03",
  "2018-02-25",
  "2022-01-24", 
  "2022-08-02"
))
evenements_post2017 <- evenements_post2017 |> filter(!date %in% exclude)
## Ajouter noms 
noms <- tribble(
  ~lieu,                            ~nom,
  "Calgary",                        "Calgary 2017",
  "Fredericton",                    "Fredericton 2018",
  "Penticton",                      "Penticton 2019",
  "Oshawa",                         "Oshawa 2020",
  "Mississauga/Milton",             "Mississauga/Milton 2022",
  "Sault Ste. Marie",               "Sault Ste. Marie 2023",
  "Winnipeg",                       "Winnipeg 2023",
  "Carry the Kettle Nakoda Nation", "Carry the Kettle 2025"
)

evenements_post2017 <- evenements_post2017 |>
  rows_update(noms, by = "lieu")
## Ajouter motif et nb article 

### Verifier
nrow(evenements_post2017)
View(evenements_post2017)

### Sauver en CSV
write.csv(evenements_post2017, "projet_session/data/evenements.csv", row.names = FALSE)
