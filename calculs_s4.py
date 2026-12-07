"""Mesures 3-5, 11-14, 20 du TP4 (recalcul depuis les sorties)."""
import json, math
import numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix, average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
import donnees as D

man = pd.read_csv("model/manifeste_echantillon.csv")
d = D.metadonnees()
print("M3 flux reel", 1 - d.cible.mean(), "echantillon", 1 - man.cible.mean(),
      "validation", 1 - man[man.jeu == "validation"].cible.mean())
va = man[man.jeu == "validation"]
print("M4 par patient: val", len(va), "pos", va.cible.sum(), "patients", va.patient_id.nunique(), "communs 0")
tr_, va_ = train_test_split(man, test_size=0.2, random_state=42, stratify=man.cible)
print("M4 ligne a ligne: val", len(va_), "pos", va_.cible.sum(), "patients", va_.patient_id.nunique(),
      "communs", len(set(tr_.patient_id) & set(va_.patient_id)))
x = D.charger_vignettes(man.isic_id.tolist())
t = D.vers_tenseur(x[:64])
print("M5", tuple(t.shape), t.dtype, float(t.min()), float(t.max()), float(t.mean()), float(t.std()))

meta = json.load(open("model/modele_meta.json"))
v = pd.read_csv("sorties/predictions_validation.csv")
y, p, pb = v.cible.to_numpy(), v.probabilite_maligne.to_numpy(), v.proba_brute.to_numpy()
dec = p >= meta["seuil"]
vn, fp, fn, vp = confusion_matrix(y, dec.astype(int), labels=[0, 1]).ravel()
print("M11 VP", vp, "FN", fn, "FP", fp, "VN", vn, "somme", vn+fp+fn+vp, "n", len(v), meta["metriques"]["matrice_confusion_validation"])
print("M12 rappel", vp/(vp+fn), "precision", vp/(vp+fp), "TFP", fp/(fp+vn), "part examinee", (vp+fp)/len(v))
for s in [0.5, 0.1, 0.05, meta["seuil_brut"], 0.01]:
    dd = pb >= s; a = int((dd & (y == 1)).sum()); b = int((dd & (y == 0)).sum())
    print("   seuil", round(s, 5), "VP", a, "FP", b, "rappel", round(a/y.sum(), 4), "precision", round(a/max(a+b, 1), 4))
nneg = int((d.cible == 0).sum()); beta = 5000 / nneg
z = math.log(meta["seuil_brut"]/(1-meta["seuil_brut"]))
print("M13 beta", beta, "ln", math.log(beta), "seuil recal", 1/(1+math.exp(-(z+math.log(beta)))),
      "decisions changees", int(((pb >= meta["seuil_brut"]) != (p >= meta["seuil"])).sum()))
pi = meta["prevalence_reelle"]; R = vp/(vp+fn); tfp = fp/(fp+vn)
prec = R*pi/(R*pi+tfp*(1-pi)); print("   precision projetee", prec, "examinees/maligne", 1/prec)
# 4.4 erreurs de deploiement
for nom, sc, th in [("brute+seuil recal", pb, meta["seuil"]), ("recal+seuil brut", p, meta["seuil_brut"])]:
    dd = sc >= th; print("Q4.4", nom, "part examinee", dd.mean(), "rappel", (dd & (y == 1)).sum()/y.sum())
w = np.where(y == 1, 1.0, 1/beta)
print("M14 PR-AUC", average_precision_score(y, p), "hasard", y.mean(), "reponderee", average_precision_score(y, p, sample_weight=w),
      "hasard reel", (y.sum())/(y.sum()+(1-y).sum()/beta))
# partie 6
mt = pd.read_csv("donnees/train-metadata.csv", usecols=["isic_id", "tbp_tile_type"])
mm = man.merge(mt, on="isic_id"); arc = d.merge(mt, on="isic_id")
for nom, dfx in (("manifeste", mm), ("positifs", arc[arc.cible == 1]), ("archive", arc), ("S2", mt)):
    print("M20", nom, len(dfx), dfx.tbp_tile_type.value_counts(normalize=True).round(4).to_dict())
