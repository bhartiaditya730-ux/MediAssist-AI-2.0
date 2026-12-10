"""
PyTorch Deep Neural Network (ANN) Training, Baseline Comparison, and Candidate Inference Service.
All candidate artifacts are isolated under experiments/user_projects/dnn_disease_prediction/.
Production models under models/ are never touched or overwritten.
"""

import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional
import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from backend.database import execute_query
from backend.services.dnn_model import TabularDiseaseDNN, set_reproducible_seed
from backend.services.dnn_preprocessing_service import (
    prepare_stratified_splits_and_preprocessor,
    validate_and_inspect_dataset,
)
from backend.services.experiment_storage import ensure_experiment_tables, save_experiment_record

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DNN_EXPERIMENTS_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "dnn_disease_prediction")
os.makedirs(DNN_EXPERIMENTS_DIR, exist_ok=True)


def _compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: Optional[np.ndarray],
    task_type: str,
) -> Dict[str, Any]:
    """Compute binary or multiclass classification metrics."""
    avg_mode = "binary" if task_type == "binary" else "macro"
    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, average=avg_mode, zero_division=0))
    rec = float(recall_score(y_true, y_pred, average=avg_mode, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, average=avg_mode, zero_division=0))
    cm = confusion_matrix(y_true, y_pred).tolist()

    roc_auc: Optional[float] = None
    if y_prob is not None:
        try:
            if task_type == "binary":
                p1 = y_prob[:, 1] if y_prob.ndim == 2 and y_prob.shape[1] >= 2 else y_prob.ravel()
                roc_auc = float(roc_auc_score(y_true, p1))
            else:
                roc_auc = float(roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro"))
        except Exception:
            roc_auc = None

    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(roc_auc, 4) if roc_auc is not None else None,
        "confusion_matrix": cm,
    }


def _predict_torch_probs(
    model: TabularDiseaseDNN,
    X_np: np.ndarray,
    task_type: str,
    device: torch.device,
) -> np.ndarray:
    """Run forward pass in eval mode and convert logits to probabilities."""
    model.eval()
    with torch.no_grad():
        xb = torch.tensor(X_np, dtype=torch.float32, device=device)
        logits = model(xb)
        if task_type == "binary":
            p1 = torch.sigmoid(logits).squeeze(-1).cpu().numpy()
            p0 = 1.0 - p1
            return np.stack([p0, p1], axis=1)
        return torch.softmax(logits, dim=1).cpu().numpy()


def train_and_evaluate_dnn(
    user_id: int,
    dataset_key: str,
    target_column: Optional[str] = None,
    hidden_layers: Optional[List[int]] = None,
    learning_rate: float = 1e-3,
    batch_size: int = 32,
    epochs: int = 60,
    dropout: float = 0.2,
    weight_decay: float = 1e-4,
    early_stopping_patience: int = 10,
    use_batch_norm: bool = True,
    val_size: float = 0.15,
    test_size: float = 0.15,
    random_state: int = 42,
) -> Dict[str, Any]:
    """
    Train a configurable PyTorch ANN, compare fairly against Logistic Regression,
    Random Forest, and Gradient Boosting on identical splits, and save candidate artifacts.
    """
    if hidden_layers is None:
        hidden_layers = [64, 32]
    if not (1e-5 <= learning_rate <= 0.1):
        raise ValueError("learning_rate must be between 1e-5 and 0.1.")
    if not (4 <= batch_size <= 512):
        raise ValueError("batch_size must be between 4 and 512.")
    if not (5 <= epochs <= 300):
        raise ValueError("epochs must be between 5 and 300.")
    if not (0.0 <= dropout < 0.9):
        raise ValueError("dropout must be in [0.0, 0.9).")
    if not (0.0 <= weight_decay <= 0.1):
        raise ValueError("weight_decay must be in [0.0, 0.1].")

    set_reproducible_seed(random_state)
    device = torch.device("cpu")

    prep = prepare_stratified_splits_and_preprocessor(
        dataset_key=dataset_key,
        user_id=user_id,
        target_column=target_column,
        val_size=val_size,
        test_size=test_size,
        random_state=random_state,
    )

    ds_meta = prep["dataset_metadata"]
    prep_cfg = prep["preprocessing_config"]
    task_type = ds_meta["task_type"]
    num_classes = ds_meta["num_classes"]
    input_dim = prep_cfg["input_dim"]
    output_dim = 1 if task_type == "binary" else num_classes

    X_train, y_train = prep["X_train"], prep["y_train"]
    X_val, y_val = prep["X_val"], prep["y_val"]
    X_test, y_test = prep["X_test"], prep["y_test"]

    train_ds = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32 if task_type == "binary" else torch.long),
    )
    drop_last = len(train_ds) > batch_size and (len(train_ds) % batch_size == 1)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, drop_last=drop_last)

    model = TabularDiseaseDNN(
        input_dim=input_dim,
        hidden_layers=hidden_layers,
        output_dim=output_dim,
        dropout=dropout,
        use_batch_norm=use_batch_norm,
    ).to(device)

    criterion: nn.Module = nn.BCEWithLogitsLoss() if task_type == "binary" else nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=max(3, early_stopping_patience // 3)
    )

    experiment_id = f"dnn_{dataset_key}_{uuid.uuid4().hex[:10]}"
    exp_dir = os.path.join(DNN_EXPERIMENTS_DIR, experiment_id)
    os.makedirs(exp_dir, exist_ok=True)
    ckpt_path = os.path.join(exp_dir, "best_model.pt")

    best_val_loss = float("inf")
    best_epoch = 0
    patience_counter = 0
    history: List[Dict[str, Any]] = []

    X_val_t = torch.tensor(X_val, dtype=torch.float32, device=device)
    y_val_t = torch.tensor(
        y_val, dtype=torch.float32 if task_type == "binary" else torch.long, device=device
    )

    t0_train = time.perf_counter()
    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

        for xb, yb in train_loader:
            xb = xb.to(device)
            yb = yb.to(device)
            optimizer.zero_grad()
            logits = model(xb)
            if task_type == "binary":
                loss = criterion(logits.squeeze(-1), yb)
                preds = (torch.sigmoid(logits.squeeze(-1)) >= 0.5).long()
                correct_train += int((preds == yb.long()).sum().item())
            else:
                loss = criterion(logits, yb)
                preds = torch.argmax(logits, dim=1)
                correct_train += int((preds == yb).sum().item())

            loss.backward()
            optimizer.step()
            running_loss += float(loss.item()) * len(xb)
            total_train += len(xb)

        train_loss = running_loss / max(total_train, 1)
        train_acc = correct_train / max(total_train, 1)

        model.eval()
        with torch.no_grad():
            val_logits = model(X_val_t)
            if task_type == "binary":
                val_loss = float(criterion(val_logits.squeeze(-1), y_val_t).item())
                val_preds = (torch.sigmoid(val_logits.squeeze(-1)) >= 0.5).long()
                val_acc = float((val_preds == y_val_t.long()).float().mean().item())
            else:
                val_loss = float(criterion(val_logits, y_val_t).item())
                val_preds = torch.argmax(val_logits, dim=1)
                val_acc = float((val_preds == y_val_t).float().mean().item())

        scheduler.step(val_loss)
        current_lr = float(optimizer.param_groups[0]["lr"])

        history.append({
            "epoch": epoch,
            "train_loss": round(train_loss, 5),
            "val_loss": round(val_loss, 5),
            "train_acc": round(train_acc, 4),
            "val_acc": round(val_acc, 4),
            "lr": current_lr,
        })

        if val_loss < best_val_loss - 1e-5:
            best_val_loss = val_loss
            best_epoch = epoch
            patience_counter = 0
            torch.save(model.state_dict(), ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= early_stopping_patience:
                break

    ann_train_time = round(time.perf_counter() - t0_train, 4)

    # Restore best validation checkpoint for final untouched test evaluation
    model.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))

    ann_train_probs = _predict_torch_probs(model, X_train, task_type, device)
    ann_train_preds = np.argmax(ann_train_probs, axis=1)
    ann_train_acc = float(accuracy_score(y_train, ann_train_preds))

    ann_val_probs = _predict_torch_probs(model, X_val, task_type, device)
    ann_val_preds = np.argmax(ann_val_probs, axis=1)
    ann_val_acc = float(accuracy_score(y_val, ann_val_preds))

    t0_inf = time.perf_counter()
    ann_test_probs = _predict_torch_probs(model, X_test, task_type, device)
    ann_inf_ms = round((time.perf_counter() - t0_inf) * 1000.0, 4)
    ann_test_preds = np.argmax(ann_test_probs, axis=1)

    ann_test_metrics = _compute_classification_metrics(y_test, ann_test_preds, ann_test_probs, task_type)
    ann_row = {
        "model_name": "PyTorch ANN",
        **ann_test_metrics,
        "train_accuracy": round(ann_train_acc, 4),
        "val_accuracy": round(ann_val_acc, 4),
        "generalization_gap": round(ann_train_acc - ann_test_metrics["accuracy"], 4),
        "training_time_sec": ann_train_time,
        "inference_time_ms": ann_inf_ms,
    }

    # Fair baseline comparison on identical train/val/test split and identical preprocessing
    baselines = [
        ("Logistic Regression", LogisticRegression(max_iter=1000, random_state=random_state)),
        ("Random Forest", RandomForestClassifier(n_estimators=150, random_state=random_state)),
        ("Gradient Boosting", GradientBoostingClassifier(random_state=random_state)),
    ]
    comparison_rows: List[Dict[str, Any]] = []
    for b_name, clf in baselines:
        bt0 = time.perf_counter()
        clf.fit(X_train, y_train)
        b_train_sec = round(time.perf_counter() - bt0, 4)

        b_tr_acc = float(accuracy_score(y_train, clf.predict(X_train)))
        b_va_acc = float(accuracy_score(y_val, clf.predict(X_val)))

        bi0 = time.perf_counter()
        b_te_pred = clf.predict(X_test)
        b_te_prob = clf.predict_proba(X_test) if hasattr(clf, "predict_proba") else None
        b_inf_ms = round((time.perf_counter() - bi0) * 1000.0, 4)

        b_metrics = _compute_classification_metrics(y_test, b_te_pred, b_te_prob, task_type)
        comparison_rows.append({
            "model_name": b_name,
            **b_metrics,
            "train_accuracy": round(b_tr_acc, 4),
            "val_accuracy": round(b_va_acc, 4),
            "generalization_gap": round(b_tr_acc - b_metrics["accuracy"], 4),
            "training_time_sec": b_train_sec,
            "inference_time_ms": b_inf_ms,
        })

    comparison_rows.append(ann_row)

    model_config = {
        "architecture": "TabularDiseaseDNN",
        "input_dim": input_dim,
        "hidden_layers": list(hidden_layers),
        "output_dim": output_dim,
        "dropout": float(dropout),
        "use_batch_norm": bool(use_batch_norm),
        "activation": "ReLU",
        "loss_function": "BCEWithLogitsLoss" if task_type == "binary" else "CrossEntropyLoss",
        "optimizer": "Adam",
        "learning_rate": float(learning_rate),
        "weight_decay": float(weight_decay),
        "batch_size": int(batch_size),
        "max_epochs": int(epochs),
        "epochs_trained": len(history),
        "best_epoch": best_epoch,
        "best_val_loss": round(best_val_loss, 5),
        "early_stopping_patience": int(early_stopping_patience),
        "random_state": int(random_state),
        "task_type": task_type,
        "class_names": prep_cfg["class_names"],
    }

    evaluation_results = {
        "experiment_id": experiment_id,
        "candidate_status": "candidate_isolated",
        "promoted_to_production": False,
        "split_sizes": prep["split_sizes"],
        "ann_metrics": ann_row,
        "baseline_comparison": comparison_rows,
        "disclaimer": (
            "Educational research output only. This candidate neural network is not clinically "
            "validated and must not be used for medical diagnosis or treatment."
        ),
    }

    # Save isolated artifacts
    joblib.dump(prep["preprocessor"], os.path.join(exp_dir, "preprocessor.joblib"))
    for fname, obj in [
        ("model_config.json", model_config),
        ("preprocessing_config.json", prep_cfg),
        ("dataset_metadata.json", ds_meta),
        ("training_history.json", history),
        ("evaluation_results.json", evaluation_results),
    ]:
        with open(os.path.join(exp_dir, fname), "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)

    rel_artifact_ref = f"experiments/user_projects/dnn_disease_prediction/{experiment_id}"
    save_experiment_record(
        experiment_id=experiment_id,
        user_id=user_id,
        dataset_name=dataset_key,
        dataset_fingerprint=ds_meta["dataset_fingerprint"],
        algorithm_name="PyTorch ANN",
        target_column=ds_meta["target_column"],
        configuration={"model_config": model_config, "preprocessing_config": prep_cfg},
        metrics={
            "test_metrics": ann_test_metrics,
            "val_accuracy": ann_row["val_accuracy"],
            "train_accuracy": ann_row["train_accuracy"],
            "generalization_gap": ann_row["generalization_gap"],
            "training_time_sec": ann_train_time,
        },
        best_params={
            "hidden_layers": str(hidden_layers),
            "learning_rate": learning_rate,
            "batch_size": batch_size,
            "dropout": dropout,
            "weight_decay": weight_decay,
            "best_epoch": best_epoch,
        },
        artifact_path=rel_artifact_ref,
        status="completed",
    )

    return {
        "experiment_id": experiment_id,
        "dataset_metadata": ds_meta,
        "model_config": model_config,
        "preprocessing_config": prep_cfg,
        "training_history": history,
        "evaluation_results": evaluation_results,
    }


def _verify_experiment_ownership(experiment_id: str, user_id: int) -> Dict[str, Any]:
    """Ensure the requested DNN experiment exists and belongs to user_id."""
    ensure_experiment_tables()
    rows = execute_query(
        """
        SELECT experiment_id, user_id, dataset_name, algorithm_name, experiment_status, created_at
        FROM ml_experiments
        WHERE experiment_id = %s AND algorithm_name = 'PyTorch ANN'
        LIMIT 1
        """,
        (experiment_id,),
    )
    if not rows:
        raise FileNotFoundError(f"DNN experiment '{experiment_id}' was not found.")
    row = rows[0]
    if int(row["user_id"]) != int(user_id):
        raise PermissionError("Access denied: experiment belongs to another user.")
    return row


def list_user_dnn_experiments(user_id: int) -> List[Dict[str, Any]]:
    """List saved PyTorch ANN experiments belonging to user_id."""
    ensure_experiment_tables()
    rows = execute_query(
        """
        SELECT experiment_id, dataset_name, experiment_status, target_column, metrics_json, created_at
        FROM ml_experiments
        WHERE user_id = %s AND algorithm_name = 'PyTorch ANN'
        ORDER BY created_at DESC
        LIMIT 50
        """,
        (user_id,),
    )
    out: List[Dict[str, Any]] = []
    for r in rows:
        try:
            m = json.loads(r.get("metrics_json") or "{}")
        except Exception:
            m = {}
        out.append({
            "experiment_id": r["experiment_id"],
            "dataset_name": r["dataset_name"],
            "status": r["experiment_status"],
            "target_column": r["target_column"],
            "test_metrics": m.get("test_metrics", {}),
            "val_accuracy": m.get("val_accuracy"),
            "generalization_gap": m.get("generalization_gap"),
            "training_time_sec": m.get("training_time_sec"),
            "created_at": str(r.get("created_at", "")),
        })
    return out


def get_dnn_experiment_detail(experiment_id: str, user_id: int) -> Dict[str, Any]:
    """Return full saved DNN experiment config, history, and evaluation results (no internal OS paths)."""
    _verify_experiment_ownership(experiment_id, user_id)
    exp_dir = os.path.join(DNN_EXPERIMENTS_DIR, experiment_id)
    if not os.path.isdir(exp_dir):
        raise FileNotFoundError(f"DNN experiment artifacts for '{experiment_id}' are missing.")

    def _load_json(name: str) -> Any:
        with open(os.path.join(exp_dir, name), "r", encoding="utf-8") as f:
            return json.load(f)

    return {
        "experiment_id": experiment_id,
        "dataset_metadata": _load_json("dataset_metadata.json"),
        "model_config": _load_json("model_config.json"),
        "preprocessing_config": _load_json("preprocessing_config.json"),
        "training_history": _load_json("training_history.json"),
        "evaluation_results": _load_json("evaluation_results.json"),
    }


def predict_with_dnn_candidate(
    experiment_id: str,
    user_id: int,
    features: Dict[str, Any],
) -> Dict[str, Any]:
    """Run inference using an isolated user-owned PyTorch ANN candidate checkpoint."""
    _verify_experiment_ownership(experiment_id, user_id)
    exp_dir = os.path.join(DNN_EXPERIMENTS_DIR, experiment_id)
    ckpt_path = os.path.join(exp_dir, "best_model.pt")
    prep_path = os.path.join(exp_dir, "preprocessor.joblib")
    cfg_path = os.path.join(exp_dir, "model_config.json")
    pcfg_path = os.path.join(exp_dir, "preprocessing_config.json")

    if not all(os.path.exists(p) for p in [ckpt_path, prep_path, cfg_path, pcfg_path]):
        raise FileNotFoundError(f"Candidate model artifacts for '{experiment_id}' are incomplete.")

    with open(cfg_path, "r", encoding="utf-8") as f:
        m_cfg = json.load(f)
    with open(pcfg_path, "r", encoding="utf-8") as f:
        p_cfg = json.load(f)

    raw_cols = p_cfg["raw_feature_columns"]
    missing_keys = [c for c in raw_cols if c not in features]
    if missing_keys:
        raise ValueError(f"Missing required feature(s): {', '.join(missing_keys)}")

    row_df = pd.DataFrame([{c: features[c] for c in raw_cols}])
    for col in p_cfg.get("zero_masked_columns", []):
        if col in row_df.columns:
            row_df[col] = row_df[col].replace(0, np.nan)

    preprocessor = joblib.load(prep_path)
    X_proc = preprocessor.transform(row_df).astype(np.float32)

    model = TabularDiseaseDNN(
        input_dim=m_cfg["input_dim"],
        hidden_layers=m_cfg["hidden_layers"],
        output_dim=m_cfg["output_dim"],
        dropout=m_cfg["dropout"],
        use_batch_norm=m_cfg["use_batch_norm"],
    )
    model.load_state_dict(torch.load(ckpt_path, map_location=torch.device("cpu"), weights_only=True))

    probs = _predict_torch_probs(model, X_proc, m_cfg["task_type"], torch.device("cpu"))[0]
    class_names = m_cfg["class_names"]
    pred_idx = int(np.argmax(probs))
    prob_map = {str(class_names[i]): round(float(probs[i]), 6) for i in range(len(class_names))}

    return {
        "experiment_id": experiment_id,
        "predicted_class": str(class_names[pred_idx]),
        "confidence": round(float(probs[pred_idx]), 6),
        "probabilities": prob_map,
        "candidate_status": "candidate_isolated",
        "disclaimer": (
            "Educational research output only. Not a medical diagnosis or treatment recommendation."
        ),
    }


def validate_dnn_dataset(dataset_key: str, user_id: int, target_column: Optional[str] = None) -> Dict[str, Any]:
    """Public wrapper for dataset validation endpoint."""
    return validate_and_inspect_dataset(dataset_key=dataset_key, user_id=user_id, target_column=target_column)
