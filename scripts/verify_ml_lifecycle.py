import os
import json
import glob
import joblib

with open(r"D:\python_ml_project\models\model_registry.json", encoding="utf-8") as f:
    reg = json.load(f)["models"]

print("=== REGISTRY & ARTIFACT VERIFICATION ===")
for key, meta in reg.items():
    if meta.get("status") == "pending":
        print(f"[PENDING] {key}: {meta.get('reason')}")
        continue
    m_dir = os.path.join(r"D:\python_ml_project\models", key)
    m_path = os.path.join(m_dir, "model.joblib")
    b_path = os.path.join(m_dir, "baseline.joblib")
    pipe = joblib.load(m_path)
    steps = list(pipe.named_steps.keys())
    feats_in = list(pipe.feature_names_in_)
    feats_meta = meta["feature_order"]
    match = (feats_in == feats_meta)
    est = type(pipe.steps[-1][1]).__name__
    print(f"\n[ACTIVE] {key} | File={os.path.exists(m_path)} | Baseline={os.path.exists(b_path)} | Pipeline={steps} | Est={est} | Match({len(feats_in)})={match}")
    print(f"  Best={meta['model_name']} | Train={meta['train_rows']} | Test={meta['test_rows']} | Feats={feats_in}")
    for alg, cv in meta["cv_scores"].items():
        tr = meta["train_scores"][alg]
        te = meta["test_results"][alg]
        gap = round(tr["train_f1"] - cv["cv_f1_mean"], 4)
        print(
            f"    {alg:30s} | CV_F1={cv['cv_f1_mean']:.4f} CV_MacroF1={cv.get('cv_f1_macro_mean', 0):.4f} CV_AUC={cv['cv_roc_auc_mean']:.4f} | "
            f"Tr_Acc={tr['train_accuracy']:.4f} Tr_F1={tr['train_f1']:.4f} (Gap={gap:+.4f}) | "
            f"Te_Acc={te['accuracy']:.4f} Prec={te['precision']:.4f} Rec={te['recall_sensitivity']:.4f} Spec={te['specificity']:.4f} "
            f"F1={te['f1_score']:.4f} AUC={te['roc_auc']:.4f} CM={te['confusion_matrix']}"
        )

obs_refs = []
for p in glob.glob(r"D:\python_ml_project\backend\**\*.py", recursive=True):
    txt = open(p, encoding="utf-8").read()
    if "ml_models" in txt or "lungcancer" in txt or "medical_insurance" in txt:
        obs_refs.append(p)
print("\nObsolete ml_models references in backend/:", obs_refs)
