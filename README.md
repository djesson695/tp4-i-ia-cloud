# TP4 : modèle de deep learning sur les vignettes ISIC

DermaScan, module « Industrialisation de l'IA dans le Cloud » (YNOV, Master 2).

## À lire

| Document | Contenu |
|---|---|
| [JOURNAL.md](JOURNAL.md) | Décisions, données et entraînement |
| [MESURES.md](MESURES.md) | Évaluation, image, déploiement et charge |
| [MODEL_CARD.md](MODEL_CARD.md) | Fiche du modèle |

## Dossiers

| Dossier | Contenu |
|---|---|
| `entrainement/` | Préparation des données, entraînement et vérification |
| `model/` | Poids, métadonnées et manifeste |
| `api-s4/` | API et Dockerfile |
| `charge/` | Scénario Locust, résultats CSV (`csv/`) et rapports HTML (`rapports/`) |
| `sorties/` | Sorties brutes |
| `captures/` | Preuves d'exécution |

Les scripts se lancent depuis la racine, par exemple `python entrainement/verifier_s4.py model`. Les données ISIC ne sont pas versionnées (dossier `donnees/` à créer).
