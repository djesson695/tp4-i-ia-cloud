# Journal, séance 4 (mesures 1 à 10, questions 0.1 à 3.6)

## Tableau de décisions

| Décision | Valeur |
|---|---|
| Nombre de négatifs (`N_NEGATIFS`) | 5 000 (mode dégradé, sans GPU) |
| Taille d'entrée | 128 px |
| Époques gelé / `layer4` dégelé | 4 / 4 |
| Taille de lot | 64 |
| Graine | 42 |
| Architecture | ResNet18 pré-entraîné ImageNet |
| Taux d'apprentissage gelé / dégelé | 0,001 / 0,0001 |
| Part de validation | 1 pli sur 5 |
| Rappel visé | 0,90 (S2 : 0,80). Valeur du code distribué ; manquer une maligne coûte plus qu'un examen de trop |
| Tag de l'image | 2.0.0 (S2 : 1.0.0) |
| Registre | `acrdermascandjabou` (groupe `rg-dermascan-s1-djabou`) |
| Métrique de sélection | PR-AUC de validation |
| Groupe de séance | `rg-dermascan-s4-djabou` |

**Question 0.1.** La graine fixe l'échantillon et le découpage (identiques partout), ainsi que l'ordre des lots et les augmentations, tirés par un générateur CPU. Elle ne garantit pas des poids finaux identiques au bit près : les calculs flottants diffèrent entre un CPU et un GPU.

**Question 0.2.** Avec si peu de malignes, répondre « bénin » partout donne déjà une exactitude très élevée, qui ne dit rien de la détection.

## Partie 1

### Mesure 1

| Relevé | Valeur |
|---|---|
| Vignettes de l'archive Permissive | 217 477 |
| Positifs et prévalence | 294 (0,135 %) |
| Patients distincts | 634 |
| Échantillon | 294 positifs + 5 000 négatifs = 5 294 |
| Prévalence de l'échantillon | 5,55 % |
| Tableau en mémoire | (5294, 128, 128, 3), uint8, 260 Mo |
| Taille d'origine (500 premières) | médiane 127 px, min 87, max 215 |
| Durée de `donnees.py` | 66,8 s (premier), 10,9 s (second, avec cache) |

### Mesure 2

| Effectif | Graine | Méthode | Prévalence d'entraînement | Empreinte du manifeste |
|---|---|---|---|---|
| 5 294 | 42 | tous les positifs + négatifs tirés uniformément sans remise | 5,55 % | `64d2e25ddd474269` |

**Question 1.1.** (1) Le taux β de négatifs gardés est connu exactement, et la recalibration en dépend. (2) Si l'archive grossit, un effectif fixe garde un échantillon de même taille et une durée d'entraînement comparable, alors qu'une fraction les ferait varier.

**Question 1.2.** La partie Permissive est sous CC-BY 4.0, alors que près de la moitié des images du jeu Kaggle sont sous licence non commerciale. DermaScan compte exploiter le modèle commercialement.

### Mesure 3 : modèle constant « bénin »

| Population | Calcul | Exactitude |
|---|---|---|
| Flux réel | 217 183 / 217 477 | 99,86 % |
| Échantillon | 5 000 / 5 294 | 94,45 % |
| Validation | 999 / 1 058 | 94,42 % |

**Question 1.3.** C'est la prévalence qui le fait bouger. La précision, la PR-AUC et l'exactitude dépendent de la part de positifs : mesurées sur l'échantillon, elles ne valent pas pour le flux réel sans correction.

## Partie 2

### Mesure 4

| Découpage | Vignettes en validation | Positifs | Patients | Patients communs |
|---|---|---|---|---|
| `decouper()` (par patient) | 1 058 | 59 | 109 | 0 |
| ligne à ligne | 1 059 | 59 | 394 | 384 |

**Question 2.1.** Le réseau apprendrait à reconnaître la peau et l'éclairage d'un patient et non la lésion. La PR-AUC de validation serait surestimée.

**Question 2.2.** `GroupShuffleSplit` ne stratifie pas : avec 294 positifs, la validation pourrait en recevoir très peu ou beaucoup trop. `StratifiedGroupKFold` sépare les patients et répartit les positifs.

### Mesure 5

| Relevé | Valeur |
|---|---|
| Forme | (64, 3, 128, 128) |
| Type | float32 |
| Minimum / maximum | -2,118 / 2,249 |
| Moyenne / écart-type | 0,531 / 0,648 |

**Question 2.3.** Les poids ont été appris avec la normalisation d'ImageNet, il faut garder la même. La moyenne n'est pas proche de 0 : les vignettes de peau sont plus claires et moins contrastées que les photographies d'ImageNet.

**Question 2.4.** (224 / 128)² = 3,06 fois plus de calcul. Les vignettes font environ 130 px : les agrandir n'ajoute aucune information.

**Question 2.5.** Une lésion n'a ni haut ni bas, alors qu'un 6 retourné devient un autre chiffre. Une variation de couleur détruirait le critère **C** (couleur) de la règle ABCDE.

**Question 2.6.** La validation doit mesurer les images telles que le service les recevra, de façon reproductible.

## Partie 3

**Question 3.1.**

| Phase | Couches qui apprennent | Paramètres entraînables | Part |
|---|---|---|---|
| Gel | `fc` | 513 | 0,005 % |
| Dégel | `fc` + `layer4` | 8 394 241 | 75,1 % |
| Total du réseau | | 11 177 025 | 100 % |

**Question 3.2.** `requires_grad = False` ne gèle pas les statistiques des couches **BatchNorm** : en mode entraînement, leurs moyennes et variances glissantes continuent de changer, sans erreur. `mode_entrainement()` laisse les couches gelées en mode évaluation.

### Mesure 6

| Relevé | Valeur |
|---|---|
| Où | Mon poste (Mac), CPU, sans GPU : mode dégradé (annexe B.3) |
| `N_NEGATIFS` | 5 000 |
| Entraînement / validation (positifs) | 4 236 (235) / 1 058 (59) |
| Chargement des données | 1,9 s (puis 3,8 s à la reprise), avec cache |

L'entraînement a été lancé avec `entrainer.py`, pas avec le notebook : celui-ci n'a donc pas de sorties.

### Mesure 7

| Époque | Phase | Durée (s) | Perte | PR-AUC | ROC-AUC | pAUC |
|---|---|---|---|---|---|---|
| 1 | tête | 82,9 | 0,2669 | 0,1541 | 0,5297 | 0,0116 |
| 2 | tête | 82,8 | 0,1941 | 0,2959 | 0,7922 | 0,0694 |
| 3 | tête | 91,7 | 0,1765 | 0,3329 | 0,8318 | 0,0883 |
| 4 | tête | 87,6 | 0,1716 | 0,3681 | 0,8568 | 0,1042 |
| 5 | dégel | 120,1 | 0,1806 | 0,4493 | 0,8777 | 0,1064 |
| 6 | dégel | 115,2 | 0,1275 | 0,3649 | 0,8178 | 0,0791 |
| 7 | dégel | 118,1 | 0,1072 | 0,4857 | 0,8845 | 0,1085 |
| 8 | dégel | 118,7 | 0,0892 | 0,4898 | 0,9027 | 0,1250 |

**Question 3.3.** Oui, à l'époque 6 : la perte baisse (0,181 → 0,128) et la PR-AUC recule (0,449 → 0,365). Explications possibles : avec 59 positifs en validation, quelques lésions déplacées suffisent à faire bouger la PR-AUC ; ou le réseau commence à surapprendre juste après le dégel. Garder la meilleure époque évite de livrer un état dégradé.

### Mesure 8

| Relevé | Valeur |
|---|---|
| Époque interrompue | 3 (les époques 1 et 2 étaient terminées) |
| Ligne au redémarrage | `reprise a l'epoque 3` |
| Époques recalculées en double | 0 |
| Taille de `reprise.pt` | non relevée (fichier supprimé à la fin de l'entraînement) |

**Question 3.4.** Le meilleur état évite de perdre le meilleur modèle rencontré avant la coupure. L'état du générateur permet de reprendre la même suite d'ordres de lots et d'augmentations ; sans lui, la reprise rejouerait les tirages du début et le résultat différerait d'un entraînement sans coupure.

### Mesure 9 : réseau seul, lot de 1

| Dispositif | p50 | p95 |
|---|---|---|
| CPU (poste, arm64 natif) | 17,0 ms | 40,4 ms |
| GPU | non disponible | |

**Question 3.5.** Un GPU accélère surtout le calcul par lots ; pour une prédiction unitaire le gain est bien plus faible (non mesuré ici). Avec 17 ms sur CPU, ce modèle n'exige pas de GPU. Le B1, avec un seul vCPU, sera plus lent que mon poste.

### Mesure 10

| Relevé | Valeur |
|---|---|
| Contrôles | 13 / 13, RENDU RECEVABLE |
| Contrôles sautés | aucun |
| sha256 de `modele.pt` | `a768d76615aff682`, égal à `sha256_poids` |
| Contrôle | `ISIC_0104229`, probabilité 0,068066 |
| Taille de `modele.pt` | 44,8 Mo |

**Question 3.6.** Un notebook se partage, avec ses cellules et ses sorties : un secret Azure y fuiterait. Et le paquet, vérifiable par ses empreintes, suffit à construire l'image sur mon poste : Colab n'a besoin d'aucun accès au registre.
