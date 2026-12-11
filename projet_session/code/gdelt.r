## Données du GDELT 
library(readr)
library(dplyr)
library(purrr)
library(tidyr)

evenements <- read_csv("projet_session/data/evenements.csv", show_col_types = FALSE)

## Requetes
requetes <- tribble(
  ~lieu,                                              ~requete,
  "Quebec City, Quebec",                              '"Quebec City" mosque',
  "Calgary",                                          'Calgary "quadruple homicide"',
  "Toronto, Ontario",                                 'Toronto "van attack"',
  "Fredericton",                                      'Fredericton shooting',
  "Penticton",                                        'Penticton shooting',
  "Multiple locations, Nova Scotia",                  '(Portapique OR "Nova Scotia shooting")',
  "Oshawa",                                           'Oshawa shooting',
  "London, Ontario",                                  'London Ontario Muslim family',
  "James Smith Cree Nation and Weldon, Saskatchewan", '"James Smith Cree Nation"',
  "Mississauga/Milton",                               'Mississauga Milton shooting',
  "Vaughan, Ontario",                                 'Vaughan condo shooting',
  "Sault Ste. Marie",                                 '"Sault Ste. Marie" shooting',
  "Winnipeg",                                         'Winnipeg rooming house shooting',
  "Ottawa, Ontario",                                  'Barrhaven',
  "Carry the Kettle Nakoda Nation",                   '"Carry the Kettle"',
  "Vancouver, British Columbia",                      '"Lapu Lapu"',
  "Tumbler Ridge, British Columbia",                  '"Tumbler Ridge"'
)
termes_pol <- '(terrorism OR terrorist OR "terror attack" OR "hate crime" OR "hate-motivated" OR extremist OR extremism OR ideology OR ideological OR radicalized OR radicalization OR manifesto OR islamophobia OR antisemitism OR racist OR "white supremacist" OR "far-right" OR jihadist OR incel OR misogyny OR "targeted attack")'
termes_sm <- '("mental health" OR "mental illness" OR "mentally ill" OR psychiatric OR psychosis OR schizophrenia OR depression OR "suicidal" OR "not criminally responsible" OR "NCR" OR "mental disorder" OR "troubled")'
termes_auto <- '(Indigenous OR "First Nation" OR "First Nations" OR Aboriginal OR Métis OR Inuit OR "on reserve" OR "reserve community" OR "band council" OR "residential school" OR "Truth and Reconciliation" OR "intergenerational trauma" OR "colonialism" OR "Treaty 4" OR "Treaty 6")'
# Requête GDELT
url_gdelt <- function(requete, date) {
  paste0("https://api.gdeltproject.org/api/v2/doc/doc?query=",
         URLencode(paste(requete, "sourcecountry:CA"), reserved = TRUE),
         "&mode=timelinevolraw&format=csv",
         "&startdatetime=", format(date, "%Y%m%d000000"),
         "&enddatetime=",   format(date + 30, "%Y%m%d235959"))
}
# GDELT répond par un message texte (pas une erreur) quand on va trop vite :
# on le détecte, on attend de plus en plus longtemps et on réessaie.
lecture <- function(url, essais = 6) {
  for (i in seq_len(essais)) {
    Sys.sleep(if (i == 1) 10 else 30 * (i - 1))
    texte <- tryCatch(paste(readLines(url, warn = FALSE, encoding = "UTF-8"), collapse = "\n"),
                      error = function(e) "")
    if (startsWith(sub("^\ufeff", "", texte), "Date,")) {
      return(read_csv(I(texte), show_col_types = FALSE))
    }
    message("Essai ", i, " échoué : ", substr(texte, 1, 60))
  }
  warning("Abandon après ", essais, " essais : ", url)
  NULL
}

# Résultats sauvegardés : si le fichier existe, on le relit au lieu de
# refaire les ~7 min de requêtes. Supprimer le fichier pour relancer.
fichier_series <- "projet_session/data/gdelt_series.rds"

if (file.exists(fichier_series)) {
  series <- readRDS(fichier_series)
} else {
  series <- evenements |>
    left_join(requetes, by = "lieu") |>
    mutate(total = map2(requete, date, ~ lecture(url_gdelt(.x, .y))),
      politique = map2(paste(requete, termes_pol), date, ~ lecture(url_gdelt(.x, .y))),
      sante_mentale = map2(paste(requete, termes_sm), date, ~ lecture(url_gdelt(.x, .y))),
      autochtone = map2(paste(requete, termes_auto), date, ~ lecture(url_gdelt(.x, .y))))
  # Ne sauvegarder que si toutes les requêtes ont réussi
  echecs <- sum(map_lgl(c(series$total, series$politique, series$sante_mentale, series$autochtone), is.null))
  if (echecs == 0) saveRDS(series, fichier_series) else warning(echecs, " requêtes ont échoué : résultats non sauvegardés")
}

# Tentative de réparation 
## Test avec Tumbler Ridge
library(dplyr); library(readr)
source("projet_session/code/gdelt.r", echo = FALSE)   # or just run the lines that create requetes, termes_* and url_gdelt

u1 <- url_gdelt('"Tumbler Ridge"', as.Date("2026-02-10"))
readLines(u1, n = 5)

Sys.sleep(6)
u2 <- url_gdelt(paste('"Tumbler Ridge"', termes_pol), as.Date("2026-02-10"))
readLines(u2, n = 5)
