"""
Reproducible Training & Untouched Test-Set Evaluation for Task 19:
1. Custom CNN (PyTorch)
2. ResNet18 Transfer Learning
3. EfficientNet-B0 Transfer Learning

Uses exact existing deduplicated manifests (train_manifest.csv, val_manifest.csv, test_manifest.csv)
without modifying candidate_model.joblib or production models/.
"""

import json
import os
import random
import sys
import time
from typing import Any, Dict, List, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, PROJECT_ROOT)

from backend.services.blood_cell_cnn_service import (
    BLOOD_CELL_CLASSES,
    BloodCellCustomCNN,
    get_cnn_eval_transform,
)
from backend.services.blood_cell_resnet_service import (
    IMAGENET_EVAL_TRANSFORM,
    build_efficientnet_b0_8class,
    build_resnet18_8class,
)

SEED = 42
DATASET_ROOT = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "datasets", "blood_cell_images")
MANIFEST_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "blood_cell_classification")
ADV_DIR = os.path.join(PROJECT_ROOT, "experiments", "user_projects", "advanced_blood_cell_classification")
for sub in ["checkpoints", "configs", "metrics", "plots", "gradcam", "logs"]:
    os.makedirs(os.path.join(ADV_DIR, sub), exist_ok=True)


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


class ManifestImageDataset(Dataset):
    def __init__(self, df: pd.DataFrame, transform: Any) -> None:
        self.paths = [os.path.join(DATASET_ROOT, p) for p in df["rel_path"].tolist()]
        self.labels = df["label_idx"].astype(int).tolist()
        self.transform = transform

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        im = Image.open(self.paths[idx]).convert("RGB")
        return self.transform(im), self.labels[idx]


def compute_class_weights(train_df: pd.DataFrame, num_classes: int = 8) -> torch.Tensor:
    counts = train_df["label_idx"].value_counts().to_dict()
    total = len(train_df)
    weights = [total / (num_classes * max(counts.get(i, 1), 1)) for i in range(num_classes)]
    return torch.tensor(weights, dtype=torch.float32)


def evaluate_loader(model: nn.Module, loader: DataLoader, criterion: nn.Module, device: torch.device) -> Dict[str, Any]:
    model.eval()
    total_loss = 0.0
    all_preds: List[int] = []
    all_true: List[int] = []
    all_probs: List[np.ndarray] = []

    with torch.no_grad():
        for xb, yb in loader:
            xb = xb.to(device)
            yb = yb.to(device)
            logits = model(xb)
            loss = criterion(logits, yb)
            total_loss += float(loss.item()) * len(yb)
            probs = torch.softmax(logits, dim=1).cpu().numpy()
            all_probs.append(probs)
            all_preds.extend(np.argmax(probs, axis=1).tolist())
            all_true.extend(yb.cpu().tolist())

    y_prob = np.concatenate(all_probs, axis=0)
    y_true = np.array(all_true)
    y_pred = np.array(all_preds)

    try:
        roc_ovr = float(roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro"))
    except Exception:
        roc_ovr = None

    return {
        "loss": round(total_loss / max(len(y_true), 1), 4),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "macro_precision": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_recall": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "weighted_f1": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "roc_auc_ovr": round(roc_ovr, 4) if roc_ovr is not None else None,
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "per_class_report": classification_report(
            y_true, y_pred, target_names=BLOOD_CELL_CLASSES, output_dict=True, zero_division=0
        ),
    }


def train_model_loop(
    model_id: str,
    model: nn.Module,
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    train_tf: Any,
    eval_tf: Any,
    class_weights: torch.Tensor,
    epochs: int,
    batch_size: int,
    lr: float,
    unfreeze_after_epoch: int = 0,
    unfreeze_prefix: str = "",
) -> Dict[str, Any]:
    set_seed(SEED)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights.to(device))

    train_loader = DataLoader(ManifestImageDataset(train_df, train_tf), batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(ManifestImageDataset(val_df, eval_tf), batch_size=batch_size, shuffle=False, num_workers=0)
    test_loader = DataLoader(ManifestImageDataset(test_df, eval_tf), batch_size=batch_size, shuffle=False, num_workers=0)

    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=2)

    ckpt_dir = os.path.join(ADV_DIR, "checkpoints", model_id)
    os.makedirs(ckpt_dir, exist_ok=True)
    ckpt_path = os.path.join(ckpt_dir, "best_model.pt")
    eval_path = os.path.join(ADV_DIR, "metrics", f"{model_id}_eval.json")

    if os.path.exists(eval_path) and os.path.exists(ckpt_path):
        print(f"[{model_id}] Found completed eval & checkpoint, skipping retrain.", flush=True)
        with open(eval_path, "r", encoding="utf-8") as f:
            return json.load(f)

    if os.path.exists(ckpt_path):
        print(f"[{model_id}] Found saved best_model.pt, evaluating untouched test set...", flush=True)
        model.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))
        test_metrics = evaluate_loader(model, test_loader, criterion, device)
        result = {
            "model_id": model_id,
            "hardware": str(device),
            "training_time_sec": None,
            "epochs_trained": epochs,
            "best_val_macro_f1": None,
            "generalization_gap": None,
            "history": [],
            "test_metrics": test_metrics,
            "split_sizes": {"train": len(train_df), "val": len(val_df), "test": len(test_df)},
        }
        with open(eval_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, default=int)
        return result

    best_val_f1 = -1.0
    history: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    for epoch in range(1, epochs + 1):
        if unfreeze_after_epoch > 0 and epoch == unfreeze_after_epoch + 1 and unfreeze_prefix:
            for name, p in model.named_parameters():
                if name.startswith(unfreeze_prefix):
                    p.requires_grad = True
            optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=lr * 0.25, weight_decay=1e-4)
            scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=2)

        model.train()
        tr_loss = 0.0
        tr_corr = 0
        tr_tot = 0
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad()
            logits = model(xb)
            loss = criterion(logits, yb)
            loss.backward()
            optimizer.step()
            tr_loss += float(loss.item()) * len(yb)
            tr_corr += int((torch.argmax(logits, dim=1) == yb).sum().item())
            tr_tot += len(yb)

        train_loss = round(tr_loss / max(tr_tot, 1), 4)
        train_acc = round(tr_corr / max(tr_tot, 1), 4)
        val_metrics = evaluate_loader(model, val_loader, criterion, device)
        scheduler.step(val_metrics["macro_f1"])

        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_metrics["loss"],
            "train_acc": train_acc,
            "val_acc": val_metrics["accuracy"],
            "val_macro_f1": val_metrics["macro_f1"],
        })
        print(
            f"[{model_id}] Epoch {epoch}/{epochs} | tr_loss={train_loss} tr_acc={train_acc} | "
            f"val_loss={val_metrics['loss']} val_acc={val_metrics['accuracy']} val_f1={val_metrics['macro_f1']}",
            flush=True,
        )

        if val_metrics["macro_f1"] > best_val_f1:
            best_val_f1 = val_metrics["macro_f1"]
            torch.save(model.state_dict(), ckpt_path)

    train_sec = round(time.perf_counter() - t0, 2)

    # Untouched test-set evaluation using best validation checkpoint
    model.load_state_dict(torch.load(ckpt_path, map_location=device, weights_only=True))
    test_metrics = evaluate_loader(model, test_loader, criterion, device)
    gen_gap = round(history[-1]["train_acc"] - test_metrics["accuracy"], 4)

    result = {
        "model_id": model_id,
        "hardware": str(device),
        "training_time_sec": train_sec,
        "epochs_trained": epochs,
        "best_val_macro_f1": best_val_f1,
        "generalization_gap": gen_gap,
        "history": history,
        "test_metrics": test_metrics,
        "split_sizes": {"train": len(train_df), "val": len(val_df), "test": len(test_df)},
    }
    with open(os.path.join(ADV_DIR, "metrics", f"{model_id}_eval.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, default=int)
    return result


def save_plots(all_results: List[Dict[str, Any]]) -> None:
    plots_dir = os.path.join(ADV_DIR, "plots")
    # 1. Loss & Accuracy curves
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for res in all_results:
        h = res["history"]
        eps = [x["epoch"] for x in h]
        axes[0].plot(eps, [x["val_loss"] for x in h], marker="o", label=f"{res['model_id']} (val)")
        axes[1].plot(eps, [x["val_acc"] for x in h], marker="o", label=f"{res['model_id']} (val)")
    axes[0].set_title("Validation Loss by Epoch")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("CrossEntropy Loss")
    axes[0].legend()
    axes[1].set_title("Validation Accuracy by Epoch")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Accuracy")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "training_validation_curves.png"), dpi=140)
    plt.close(fig)


def main() -> None:
    set_seed(SEED)
    train_df = pd.read_csv(os.path.join(MANIFEST_DIR, "train_manifest.csv"))
    val_df = pd.read_csv(os.path.join(MANIFEST_DIR, "val_manifest.csv"))
    test_df = pd.read_csv(os.path.join(MANIFEST_DIR, "test_manifest.csv"))
    cw = compute_class_weights(train_df, num_classes=len(BLOOD_CELL_CLASSES))

    # 1. Custom CNN (native 64x64 RGB, full 11,952 train / 2,561 val / 2,562 untouched test)
    cnn_train_tf = transforms.Compose([
        transforms.Resize((64, 64)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])
    cnn_eval_tf = get_cnn_eval_transform(64)
    with open(os.path.join(ADV_DIR, "configs", "custom_cnn_config.json"), "w", encoding="utf-8") as f:
        json.dump({"model_id": "custom_cnn", "image_size": 64, "epochs": 4, "batch_size": 128, "lr": 1.5e-3, "seed": SEED}, f, indent=2)
    res_cnn = train_model_loop(
        "custom_cnn", BloodCellCustomCNN(num_classes=8),
        train_df, val_df, test_df, cnn_train_tf, cnn_eval_tf, cw,
        epochs=4, batch_size=128, lr=1.5e-3,
    )

    # Stratified CPU-bounded subsets for 224x224 Transfer Learning; always evaluate on FULL untouched test_df (2,562)
    tl_train_df = pd.concat(
        [g.sample(min(len(g), 400), random_state=SEED) for _, g in train_df.groupby("label_idx")],
        ignore_index=True,
    )
    tl_val_df = pd.concat(
        [g.sample(min(len(g), 100), random_state=SEED) for _, g in val_df.groupby("label_idx")],
        ignore_index=True,
    )
    cw_tl = compute_class_weights(tl_train_df, num_classes=len(BLOOD_CELL_CLASSES))

    # 2. ResNet18 Transfer Learning (224x224 RGB)
    tl_train_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    resnet = build_resnet18_8class(pretrained=True)
    for name, p in resnet.named_parameters():
        if not name.startswith("fc."):
            p.requires_grad = False
    with open(os.path.join(ADV_DIR, "configs", "resnet18_config.json"), "w", encoding="utf-8") as f:
        json.dump({"model_id": "resnet18", "image_size": 224, "epochs": 2, "batch_size": 64, "lr": 1e-3, "train_subset": len(tl_train_df), "val_subset": len(tl_val_df), "test_full": len(test_df), "unfreeze_layer4_after_epoch": 1, "seed": SEED}, f, indent=2)
    res_res = train_model_loop(
        "resnet18", resnet,
        tl_train_df, tl_val_df, test_df, tl_train_tf, IMAGENET_EVAL_TRANSFORM, cw_tl,
        epochs=2, batch_size=64, lr=1e-3, unfreeze_after_epoch=1, unfreeze_prefix="layer4.",
    )

    # 3. EfficientNet-B0 Transfer Learning (224x224 RGB)
    eff = build_efficientnet_b0_8class(pretrained=True)
    for name, p in eff.named_parameters():
        if not name.startswith("classifier."):
            p.requires_grad = False
    with open(os.path.join(ADV_DIR, "configs", "efficientnet_b0_config.json"), "w", encoding="utf-8") as f:
        json.dump({"model_id": "efficientnet_b0", "image_size": 224, "epochs": 2, "batch_size": 64, "lr": 1e-3, "train_subset": len(tl_train_df), "val_subset": len(tl_val_df), "test_full": len(test_df), "unfreeze_last_block_after_epoch": 1, "seed": SEED}, f, indent=2)
    res_eff = train_model_loop(
        "efficientnet_b0", eff,
        tl_train_df, tl_val_df, test_df, tl_train_tf, IMAGENET_EVAL_TRANSFORM, cw_tl,
        epochs=2, batch_size=64, lr=1e-3, unfreeze_after_epoch=1, unfreeze_prefix="features.7.",
    )

    # Load existing MLP baseline metrics for comparison
    with open(os.path.join(MANIFEST_DIR, "evaluation_results.json"), "r", encoding="utf-8") as f:
        mlp_eval = json.load(f)
    mlp_tm = mlp_eval["test_metrics"]
    mlp_fit = next((r["fit_seconds"] for r in mlp_eval.get("validation_comparison", []) if r.get("algorithm") == "mlp_classifier"), None)

    comparison = [
        {
            "model_id": "mlp_baseline",
            "architecture": "Scikit-learn MLP (278-dim 64x64 handcrafted features)",
            "test_accuracy": mlp_tm["accuracy"],
            "macro_precision": mlp_tm["macro_precision"],
            "macro_recall": mlp_tm["macro_recall"],
            "macro_f1": mlp_tm["macro_f1"],
            "weighted_f1": None,
            "training_time_sec": mlp_fit,
        }
    ]
    for r, arch in [
        (res_cnn, "PyTorch Custom CNN (64x64 RGB)"),
        (res_res, "PyTorch ResNet18 Transfer Learning (224x224 RGB)"),
        (res_eff, "PyTorch EfficientNet-B0 Transfer Learning (224x224 RGB)"),
    ]:
        tm = r["test_metrics"]
        comparison.append({
            "model_id": r["model_id"],
            "architecture": arch,
            "test_accuracy": tm["accuracy"],
            "macro_precision": tm["macro_precision"],
            "macro_recall": tm["macro_recall"],
            "macro_f1": tm["macro_f1"],
            "weighted_f1": tm["weighted_f1"],
            "training_time_sec": r["training_time_sec"],
        })

    with open(os.path.join(ADV_DIR, "metrics", "comparison_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"comparison": comparison}, f, indent=2)
    save_plots([res_cnn, res_res, res_eff])
    print("ALL_TASK19_MODELS_TRAINED_AND_EVALUATED", flush=True)


if __name__ == "__main__":
    main()
