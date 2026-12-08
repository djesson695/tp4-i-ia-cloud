# Mesures, séance 4 (mesures 11 à 21, questions 4.1 à 7.1)

## Partie 4

### Mesure 11 : matrice au seuil

| | Prédit a_examiner | Prédit surveillance |
|---|---|---|
| Malin | VP = 54 | FN = 5 |
| Bénin | FP = 273 | VN = 726 |

Somme : 1 058, égale au nombre de vignettes de validation. Matrice identique à celle du meta.

**Question 4.1.** Ma matrice ne diffère pas. Le seuil de `precision_recall_curve` est toujours le score d'une lésion existante : celle-ci est exactement à la limite, et un arrondi à l'écriture puis la relecture d'un fichier texte peuvent la faire passer de l'autre côté.

### Mesure 12

| Métrique | Formule | Valeur |
|---|---|---|
| Rappel | VP / (VP + FN) | 91,5 % |
| Précision en validation | VP / (VP + FP) | 16,5 % |
| Taux de faux positifs | FP / (FP + VN) | 27,3 % |
| Part envoyée en examen | (VP + FP) / total | 30,9 % |

| Seuil sur `proba_brute` | VP | FP | Rappel | Précision |
|---|---|---|---|---|
| 0,5 | 26 | 21 | 44,1 % | 55,3 % |
| 0,1 | 43 | 76 | 72,9 % | 36,1 % |
| 0,05 | 47 | 130 | 79,7 % | 26,6 % |
| `seuil_brut` (0,0163) | 54 | 273 | 91,5 % | 16,5 % |
| 0,01 | 55 | 367 | 93,2 % | 13,0 % |

**Question 4.2.** Non : à 0,5, 33 malignes sur 59 partent en surveillance. Les probabilités apprises sur une prévalence artificielle n'ont pas de sens absolu, et 0,5 n'a aucun statut particulier.

### Mesure 13 : recalibration

| Grandeur | Mon calcul | Meta |
|---|---|---|
| β | 5 000 / 217 183 = 0,023022 | 0,023022 |
| ln β | -3,7713 | -3,7713 |
| Seuil brut | | 0,016321 |
| Seuil recalibré | 0,000382 | 0,000382 |
| Décisions changées | 0 | |
| Précision projetée sur le flux réel | 0,451 % | 0,451 % |
| Lésions examinées par maligne | 222 | 222 |
| Même grandeur en S2 | 169 (à rappel 0,80) | |

**Question 4.3.** Pour le dermatologue, `probabilite_maligne` devient un risque à la bonne échelle, et non un score gonflé. Pour l'analyste de S5, la distribution servie est comparable à la prévalence réelle.

**Question 4.4.**

| Erreur | Part en examen | Rappel |
|---|---|---|
| 1. `proba_brute` avec le seuil recalibré | 93,1 % | 98,3 % |
| 2. Probabilité recalibrée avec le seuil brut | 4,9 % | 47,5 % |

La seconde est la plus dangereuse : plus d'une maligne sur deux n'est pas signalée. La première surcharge les dermatologues.

**Question 4.5.** Il faudrait ajouter aussi -ln w : la correction deviendrait ln β - ln w.

### Mesure 14

| Mesure | PR-AUC | Hasard |
|---|---|---|
| S4, validation sous-échantillonnée | 0,490 | 0,056 |
| S4, négatifs repondérés par 1/β | 0,045 | 0,0014 |
| S2, flux réel | 0,030 | 0,0013 |

**Question 4.6.** La précision dépend du nombre de faux positifs face aux vrais positifs, donc de la prévalence ; la ROC-AUC utilise des taux calculés à l'intérieur de chaque classe. À prévalence égale, l'écart se réduit à 0,045 contre 0,030. Il suggère un avantage du CNN sans le prouver : lésions différentes et 59 positifs contre 130.

## Partie 5

### Écarts avec l'énoncé

- L'énoncé suppose que l'image de S2 est basée sur Wolfi et qu'une seule ligne change. Mon image de S2 est basée sur `python:3.12.7-slim-bookworm`. Pour passer le seuil « zéro CVE », `api-s4/Dockerfile` utilise `cgr.dev/chainguard/wolfi-base`, retire pip dans le même `RUN` et n'a plus la création d'utilisateur (UID 10001 numérique conservé). La différence dépasse donc la ligne `MODEL_PATH`.
- Les valeurs de `decision` changent : S2 répondait `examen_recommande` / `pas_de_signalement`, l'API S4 fournie répond `a_examiner` / `surveillance`.

**Question 5.1.** (1) Chargement : un `ResNet18` avec ses poids et `modele_meta.json` remplace le paquet joblib. (2) `/predict` reçoit une image au lieu de 39 variables en JSON. (3) La correction de prior est ajoutée au logit. (4) `/model/info` décrit l'architecture, l'échantillonnage et l'empreinte au lieu des colonnes. Les routes, les codes 400 et 503 et les clés de la réponse de `/predict` ne changent pas : les postes de consultation lisent la même réponse. Les valeurs de `decision`, elles, changent (voir ci-dessus) et il faudrait les en avertir.

**Question 5.2.** `weights=None` évite tout téléchargement au démarrage du conteneur. `weights_only=True` empêche l'exécution de code arbitraire caché dans le fichier chargé.

**Question 5.3.** Le multipart évite le surcoût d'environ 33 % du base64, et le fichier est envoyé tel quel sans encodage ni décodage côté client et serveur.

### Mesure 15

| Relevé | Valeur |
|---|---|
| Construction à froid (`--no-cache`, téléchargements compris) | 281 s |
| Taille de l'image S4 | 1,08 Go |
| Taille de l'image S2, même commande, amd64 | 466 Mo (512 Mo pour le build arm64) |
| `docker scout cves` | 0 C / 0 H / 0 M / 0 L, code retour 0 |
| Exceptions | aucune |

### Mesure 16

| Relevé | Valeur |
|---|---|
| Premier `/health` à 200 sous `--network none` | 44,5 s |
| Corps de `/health` | `status: ok`, `model_loaded: true` |
| Image de contrôle | probabilité 0,068065, `a_examiner` |
| Meta et écart | 0,068066, écart 0,000001 |
| Sans image / fichier non image | 400 / 400 |

**Question 5.4.** Les pixels différeraient, donc les probabilités aussi, sans aucune erreur. Seule la comparaison avec l'image de contrôle le détecte.

### Mesure 17 : S2 / S4

Les deux images tournent en **amd64 émulé** sur un Mac arm64, avec la même procédure (`sorties/local_s4.txt`, `sorties/local_s2_amd64.txt`).

| Grandeur | S2 | S4 |
|---|---|---|
| Taille de l'image | 466 Mo | 1,08 Go |
| Fichier de modèle | 9,5 Ko | 44,8 Mo |
| Construction à froid | 31 s (build arm64 natif, non comparable) | 281 s |
| Démarrage jusqu'au premier 200 | 25,4 s | 31,9 s |
| Latence `/predict` p50 / p95 | 75 / 80 ms | 3 654 / 3 833 ms |
| Mémoire au repos | 363 Mio | 467 Mio |
| Réseau seul, lot de 1 (mesure 9, natif) | | 17 / 40 ms |

L'écart entre 17 ms (natif) et 3 654 ms (conteneur) vient probablement en grande partie de l'émulation ; je ne l'ai pas isolé. La mesure sur Azure (amd64 natif, 220 ms en appels successifs) le confirme.

**Question 5.5.** 3 600 / 3,654 = environ **985 lésions par heure** au mieux avec un worker. Ce chiffre ignore le réseau et la file d'attente. Il vient toutefois d'un poste émulé : le B1 peut être plus rapide ou plus lent, seule la mesure 19 le dira.

### Mesure 18 : le service S4 en ligne

URL : `https://dermascan-api-s4-djabou.azurewebsites.net` (plan B1, francecentral). Sorties brutes : `sorties/azure_*.txt`.

| Relevé | Valeur |
|---|---|
| `docker push` | 68 s, 342 Mo compressés |
| Digest de `2.0.0` | `sha256:c093e168414a55f8b2c86e1fcb770aea6725f6f2fff9f193567f50382287986c` |
| Tags du dépôt `dermascan-api` | `1.0.0`, `2.0.0`, `s3-backup` |
| Restart → premier 200 sur `/health` | 112 s (limite fixée à 600 s) |
| `version` / `version_deployee` | 2.0.0 / 2.0.0 |
| Image de contrôle | probabilité 0,068065, `a_examiner` |
| 20 appels successifs, p50 / p95 | 220 / 259 ms |

**Incident observé.** La plateforme a remplacé le conteneur peu après le déploiement (nouveau démarrage à 16:56:27 UTC, sonde réussie après 74 s, ancien conteneur arrêté à 16:58:06). Je n'ai pas identifié la cause. Mes 20 premiers appels (p50 1 611 ms) et le premier palier tombaient pendant cette période : je les ai refaits. L'ancien palier est conservé sous `charge/*/palier_s4_1perturbe*` (p95 4 300 ms, aucun échec).

### Mesure 19 : charge

| Palier | Utilisateurs | Débit (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Échecs (%) |
|---|---|---|---|---|---|---|
| S4, 1 (relance) | 10 | 2,45 | 120 | 340 | 660 | 0 |
| S4, 2 | 20 | 4,44 | 170 | 3 200 | 4 800 | 0 |
| S4, 2 (relance, avec processeur) | 20 | 4,60 | 130 | 970 | 3 900 | 0 |
| S3, même nombre d'utilisateurs | 10 | 2,46 | 65 | 220 | 360 | 0 |

Ligne `Aggregated`. Sur `/predict` seul à 10 utilisateurs : S4 p50 130 ms et p95 370 ms, S3 p50 69 ms et p95 230 ms. `Http5xx` : 0 pendant les deux premiers paliers lancés ; mémoire du plan d'environ 81 %. 

**Relance du palier 2** (17:37 à 17:40 UTC, après redéploiement, conteneur inchangé pendant le test ; `sorties/azure_relance_palier2.txt`) : processeur du plan **52 % au maximum** par minute, mémoire 81 %, `Http5xx` 0. Sur `/predict` seul : p50 150 ms, p95 1 000 ms. J'avais supprimé le premier groupe sans relever le processeur à ce palier. L'écart de p95 avec le premier passage (3 200 contre 970 ms) montre que la queue de latence varie beaucoup d'un test à l'autre.

Le processeur n'est pas saturé alors que le p95 monte : mon hypothèse est une file d'attente derrière l'unique worker Gunicorn, non vérifiée.

Le palier 2 a été lancé avant la relance du palier 1, après le remplacement du conteneur.

**Question 5.6.** À 10 utilisateurs, le p50 de `/predict` passe de 69 à 130 ms. Cela correspond au poids du réseau : 17 ms par inférence sur mon poste (mesure 9), davantage sur le vCPU du B1, contre une régression logistique quasi instantanée. Les 3 654 ms de la mesure 17 venaient bien de l'émulation. L'engagement de S3 (« jusqu'à 10 utilisateurs, 95 % des prédictions en moins de 230 ms ») **ne tient plus** : p95 de 370 ms.

## Mesure 20 : modalités d'éclairage (rappel de la model card, partie 6)

| Population | Lésions | 3D: white | 3D: XP |
|---|---|---|---|
| Manifeste | 5 294 | 55,23 % | 44,77 % |
| Positifs de l'archive Permissive | 294 | 66,33 % | 33,67 % |
| Archive Permissive entière | 217 477 | 52,73 % | 47,27 % |
| `train-metadata.csv` complet (S2) | 401 059 | 28,71 % | 71,29 % |

## Nettoyage

### Mesure 21 (`sorties/azure_nettoyage.txt`)

| Contrôle | Observation |
|---|---|
| Ressources de `$RG` avant destruction | `plan-dermascan-s4-djabou` et `dermascan-api-s4-djabou` |
| Attribution `AcrPull` | supprimée avant le groupe (0 restante) |
| `az group exists` sur le groupe de séance | `false` |
| `az group exists` sur le groupe du registre | `true` |
| Tags du registre après nettoyage | `1.0.0`, `2.0.0`, `s3-backup` |
| Point de reprise et session Colab | sans objet : entraînement sur mon poste |
| Crédit restant (7 décembre 2026) | 27 € sur 91 € ; 11,52 € de coûts en décembre. Pas de relevé séparé entre S3 et S4, faits le même jour |

Le groupe a ensuite été recréé pour la relance du palier 2, puis détruit de la même façon (attribution supprimée, `exists` à `false`).

**Question 7.1.** L'abonnement contient plusieurs groupes aux noms proches, dont celui du registre, qu'il ne faut jamais détruire. La garde refuse tout autre groupe que `rg-dermascan-s4-*`, même si `$RG` a été écrasé par un ancien terminal.
