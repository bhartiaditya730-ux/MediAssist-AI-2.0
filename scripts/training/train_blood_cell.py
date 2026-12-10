"""
Task 29 - Phase 4: Experimental 6-Class Blood Cell PyTorch Training Script
Matches blood-cell-cancer-detection.ipynb's 6-class subset (excluding 'ig' and 'neutrophil')
while using PyTorch ResNet18 transfer learning (224x224 RGB) on CPU with low RAM footprint.
Stores artifacts under models/experimental/blood_cell/ without touching the 8-class system.
"""

from datetime import datetime, timezone
import json
import os
import time
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset, TensorDataset
from torchvision import models, transforms

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_ROOT = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "datasets", "blood_cell_images")
MANIFEST_DIR = os.path.join(PROJECT_ROOT, "data", "user_ml_projects", "experiments", "blood_cell_classification")
OUT_DIR = os.path.join(PROJECT_ROOT, "models", "experimental", "blood_cell")

EXCLUDED_CLASSES = {"ig", "neutrophil"}
SELECTED_CLASSES: List[str] = ["basophil", "eosinophil", "erythroblast", "lymphocyte", "monocyte", "platelet"]
CLASS_TO_IDX: Dict[str, int] = {c: i for i, c in enumerate(SELECTED_CLASSES)}
IMG_SIZE = 224


class ManifestImageDataset(Dataset):
    def __init__(self, df: pd.DataFrame, transform):
        self.df = df.reset_index(drop=True)
        self.transform = transform

    def __len__(self) -> int:
        return len(self.df)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        row = self.df.iloc[idx]
        path = os.path.join(DATA_ROOT, row["rel_path"])
        with Image.open(path) as img:
            img = img.convert("RGB")
            x = self.transform(img)
        return x, CLASS_TO_IDX[row["label"]]


def _load_split(name: str) -> pd.DataFrame:
    df = pd.read_csv(os.path.join(MANIFEST_DIR, f"{name}_manifest.csv"))
    return df[df["label"].isin(SELECTED_CLASSES)].reset_index(drop=True)


def _extract_backbone_features(backbone: nn.Module, df: pd.DataFrame, transform) -> Tuple[torch.Tensor, torch.Tensor]:
    ds = ManifestImageDataset(df, transform)
    loader = DataLoader(ds, batch_size=64, shuffle=False, num_workers=0)
    feats_list, labels_list = [], []
    backbone.eval()
    with torch.inference_mode():
        for xb, yb in loader:
            fb = backbone(xb)
            feats_list.append(fb.cpu())
            labels_list.append(yb.cpu())
    return torch.cat(feats_list, dim=0), torch.cat(labels_list, dim=0)


def main() -> None:
    t0 = time.perf_counter()
    torch.manual_seed(42)
    np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    train_df = _load_split("train")
    val_df = _load_split("val")
    test_df = _load_split("test")

    eval_tf = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    weights = models.ResNet18_Weights.DEFAULT
    full_resnet = models.resnet18(weights=weights)
    in_features = full_resnet.fc.in_features
    full_resnet.fc = nn.Identity()

    print(f"Extracting 512-d ResNet18 features | train={len(train_df)}, val={len(val_df)}, test={len(test_df)}...")
    X_tr, y_tr = _extract_backbone_features(full_resnet, train_df, eval_tf)
    X_va, y_va = _extract_backbone_features(full_resnet, val_df, eval_tf)
    X_te, y_te = _extract_backbone_features(full_resnet, test_df, eval_tf)

    # Class-weighted CrossEntropyLoss for imbalanced classes
    counts = np.bincount(y_tr.numpy(), minlength=len(SELECTED_CLASSES)).astype(np.float32)
    class_weights = torch.tensor(counts.sum() / (len(SELECTED_CLASSES) * counts), dtype=torch.float32)

    head = nn.Sequential(
        nn.Dropout(0.25),
        nn.Linear(in_features, len(SELECTED_CLASSES)),
    )
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = torch.optim.AdamW(head.parameters(), lr=2e-3, weight_decay=1e-4)

    tr_loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=128, shuffle=True)
    best_val_f1 = -1.0
    best_state = None
    best_epoch = 0

    for epoch in range(1, 26):
        head.train()
        for xb, yb in tr_loader:
            optimizer.zero_grad()
            loss = criterion(head(xb), yb)
            loss.backward()
            optimizer.step()

        head.eval()
        with torch.inference_mode():
            va_preds = head(X_va).argmax(dim=1).numpy()
        val_f1 = float(f1_score(y_va.numpy(), va_preds, average="macro"))
        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            best_epoch = epoch
            best_state = {k: v.clone() for k, v in head.state_dict().items()}

    head.load_state_dict(best_state)
    head.eval()
    with torch.inference_mode():
        tr_preds = head(X_tr).argmax(dim=1).numpy()
        te_logits = head(X_te)
        te_preds = te_logits.argmax(dim=1).numpy()

    train_acc = round(float(accuracy_score(y_tr.numpy(), tr_preds)), 4)
    test_acc = round(float(accuracy_score(y_te.numpy(), te_preds)), 4)
    test_prec = round(float(precision_score(y_te.numpy(), te_preds, average="macro")), 4)
    test_rec = round(float(recall_score(y_te.numpy(), te_preds, average="macro")), 4)
    test_f1 = round(float(f1_score(y_te.numpy(), te_preds, average="macro")), 4)
    cm = confusion_matrix(y_te.numpy(), te_preds).tolist()
    rep = classification_report(y_te.numpy(), te_preds, target_names=SELECTED_CLASSES, digits=4)

    # Assemble complete end-to-end model (backbone + trained head)
    full_resnet.fc = head
    ckpt_path = os.path.join(OUT_DIR, "resnet18_6class.pt")
    torch.save(
        {
            "architecture": "resnet18_6class_transfer",
            "state_dict": full_resnet.state_dict(),
            "classes": SELECTED_CLASSES,
            "excluded_classes": sorted(EXCLUDED_CLASSES),
            "img_size": IMG_SIZE,
            "best_epoch": best_epoch,
        },
        ckpt_path,
    )

    elapsed = round(time.perf_counter() - t0, 2)
    meta = {
        "task": "Task 29 Experimental 6-Class Blood Cell",
        "dataset": "data/user_ml_projects/datasets/blood_cell_images",
        "excluded_classes": sorted(EXCLUDED_CLASSES),
        "classes": SELECTED_CLASSES,
        "train_rows": int(len(train_df)),
        "val_rows": int(len(val_df)),
        "test_rows": int(len(test_df)),
        "class_distribution_train": {c: int((train_df["label"] == c).sum()) for c in SELECTED_CLASSES},
        "img_size": IMG_SIZE,
        "best_epoch": best_epoch,
        "best_val_f1_macro": round(best_val_f1, 4),
        "train_accuracy": train_acc,
        "test_accuracy": test_acc,
        "test_precision_macro": test_prec,
        "test_recall_macro": test_rec,
        "test_f1_macro": test_f1,
        "overfit_acc_gap": round(train_acc - test_acc, 4),
        "confusion_matrix": cm,
        "training_seconds_cpu": elapsed,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    with open(os.path.join(OUT_DIR, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(rep)

    print(f"BLOOD_CELL_6CLASS_OK | sec={elapsed} | test_acc={test_acc} | test_f1_macro={test_f1} | best_epoch={best_epoch}")
    print(rep)


if __name__ == "__main__":
    main()
