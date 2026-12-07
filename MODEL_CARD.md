# Model card — DermaScan, tri de lésions cutanées

## Usage prévu
Le tri : classer par probabilité de malignité les lésions détectées par les cabines, pour décider lesquelles méritent un examen par un dermatologue. Rien d'autre.

**S4 (modèle 2.0.0).** Même usage de tri, à partir de la vignette de la lésion (ResNet18) au lieu des mesures de la cabine.

## Usage explicitement exclu
- Diagnostic : la décision `pas_de_signalement` ne signifie pas « bénin ».
- Remplacement de l'examen d'un dermatologue.
- Utilisation sur des enfants, ou sur une population dont la prévalence diffère nettement de celle de l'entraînement, sans réétalonnage du seuil.
- Dépistage dans une consultation spécialisée.

**S4.** Photographies d'une autre nature que les vignettes du scanner corporel (smartphone, dermatoscope).

## Données d'entraînement
ISIC 2024 (`train-metadata.csv`, International Skin Imaging Collaboration) : 401 059 lésions, 1 042 patients, 393 malignes. Prévalence de 0,098 %, 0,087 % sur l'ensemble d'entraînement du découpage, ce qui est très inférieur à la prévalence d'une consultation spécialisée. Les lésions viennent de plusieurs centres hospitaliers, dont 7 apparaissent dans la colonne `attribution`.

**S4.** ISIC 2024 SLICE-3D Permissive, licence CC-BY 4.0. Échantillon de 5 294 vignettes (294 positifs, 5 000 négatifs, graine 42), manifeste `64d2e25ddd474269`. Prévalence d'entraînement 5,55 %, réelle 0,135 %.

Attribution : « International Skin Imaging Collaboration. SLICE-3D 2024 Permissive Challenge Dataset. International Skin Imaging Collaboration https://doi.org/10.34970/2024-slice-3d-permissive (2024). » Images issues de : Memorial Sloan Kettering Cancer Center, FNQH Cairns, The University of Queensland, Melanoma Institute Australia, University of Athens Medical School.

## Variables utilisées
39 variables : 34 numériques (mesures de la cabine : couleur, taille, contour, symétrie, position 3D, âge) et 5 catégorielles (`sex`, `anatom_site_general`, `tbp_tile_type`, `tbp_lv_location`, `tbp_lv_location_simple`).

**S4.** Uniquement les pixels de la vignette, redimensionnée en 128 × 128 (bilinéaire) et normalisée avec les statistiques d'ImageNet.

## Variables écartées, avec le motif
- Fuites (diagnostic ou renseignées après diagnostic) : `iddx_full`, `iddx_1` à `iddx_5`, `mel_thick_mm`, `mel_mitotic_index`, `lesion_id`.
- Identifiants : `isic_id`, `patient_id`.
- Constantes : `image_type`.
- Absentes en production : `tbp_lv_dnn_lesion_confidence` (sortie d'un autre modèle).
- Provenance (raccourci) : `attribution`, `copyright_license`.

**S4.** Toutes les variables tabulaires : le modèle ne lit que l'image. `patient_id` sert seulement au découpage.

## Performance
Sur 100 054 lésions de test (261 patients, 130 malignes), découpage par patient : PR-AUC 0,030 contre 0,0013 pour le hasard (environ 23 fois mieux), ROC-AUC 0,892. La PR-AUC reste très basse en valeur absolue. Le score vient d'un seul découpage et varie avec la graine.

**S4.** Validation de 1 058 vignettes (109 patients, 59 positifs) : PR-AUC 0,490 (hasard 0,056) ; repondérée à la prévalence réelle 0,045 (hasard 0,0014) ; ROC-AUC 0,903. La validation a servi à choisir l'époque et le seuil : ces chiffres sont optimistes.

## Seuil et compromis
Rappel visé 0,80, fixé avant les mesures. Seuil 0,4619 : rappel de 0,80 sur le test, précision de 0,59 %, soit **169 lésions examinées par maligne trouvée**, et 26 malignes sur 130 manquées.

**S4.** Rappel visé 0,90. Seuil brut 0,016321, seuil recalibré 0,000382. Rappel 91,5 % en validation, 5 malignes sur 59 manquées, **222 lésions examinées par maligne trouvée** sur le flux réel.

## Populations et angles morts
Le jeu vient d'hôpitaux occidentaux, avec une médiane de 60 ans (de 5 à 85 ans) : enfants et personnes très âgées sont peu représentés. Aucun phototype n'est fourni, donc la performance sur peaux foncées n'est pas mesurable avec ces données. Un centre (Memorial Sloan Kettering) fournit 32 % des lignes. Le sexe est manquant pour 2,9 % des lésions.

**S4.** Répartition des modalités d'éclairage (`tbp_tile_type`), référence de dérive pour la S5 (mesure 20) :

| Population | Lésions | 3D: white | 3D: XP |
|---|---|---|---|
| Manifeste | 5 294 | 55,23 % | 44,77 % |
| Positifs de l'archive Permissive | 294 | 66,33 % | 33,67 % |
| Archive Permissive entière | 217 477 | 52,73 % | 47,27 % |
| `train-metadata.csv` complet (S2) | 401 059 | 28,71 % | 71,29 % |

**Question 6.1.** Non : le jeu complet est majoritairement en `3D: XP`, l'archive Permissive en `3D: white`. Sur un flux composé comme le jeu complet, les performances annoncées ne sont plus garanties. C'est une **dérive des covariables**, mesurée en séance 5.

**Question 6.2.** Je refuserais de garantir les performances sur les peaux foncées (le phototype n'est pas fourni) et sur les enfants et adolescents (il faudrait une évaluation par tranche d'âge, avec assez de malignes dans chacune). Les 634 patients viennent de cinq institutions seulement.

**Question 6.3.** Hacher une vignette ne la pseudonymise pas : l'empreinte reconnaît seulement le même fichier, et l'image reste une donnée de santé. Je journalise l'horodatage, un identifiant de requête, l'empreinte du fichier, le digest de l'image du service, la probabilité, le seuil, la décision et la latence, mais pas la vignette. J'y ajoute ses dimensions et sa luminosité moyenne comme indices de dérive. Je perds les covariables (âge, sexe, site, éclairage), donc la possibilité de dire quelle population a changé.

## Versions
Modèle `1.0.0` ; image `dermascan-api:1.0.0` ; digest `sha256:8279320bce2eb0feaf375b99658b1bf691ff5d6aaac347c2e36cd6fbe07155f6` (registre `acrdermascandjabou`, tag `1.0.0`). Environnement d'entraînement : Python 3.12.5, scikit-learn 1.9.1, pandas 3.1.1, numpy 2.5.5, joblib 1.6.0.

**S4.** Modèle `2.0.0`, `sha256_poids` `a768d76615aff682484037b62af0a1967ea8326d4a3c25a3994c67f283158717`. Environnement d'entraînement : Python 3.12.5, torch 2.11.0, torchvision 0.26.0 (l'image de service épingle torch 2.14.1 et torchvision 0.29.1). Image `dermascan-api:2.0.0`, digest `sha256:c093e168414a55f8b2c86e1fcb770aea6725f6f2fff9f193567f50382287986c` (registre `acrdermascandjabou`).
