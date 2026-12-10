"""
Reproducible Fine-Tuning & Independent Evaluation of PubMedBERT on BC5CDR
for:
1. Biomedical Text Classification (CrossEntropyLoss)
2. Biomedical Named Entity Recognition (BIO Token Classification + seqeval)

All artifacts remain strictly isolated under:
experiments/user_projects/transformer_healthcare_nlp/
"""

import json
import os
import random
import time
from typing import Any, Dict, List, Tuple
import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoModelForTokenClassification,
    AutoTokenizer,
)
from sklearn.metrics import (
    accuracy_score,
    classification_report as sk_classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from seqeval.metrics import (
    classification_report as seq_classification_report,
    f1_score as seq_f1_score,
    precision_score as seq_precision_score,
    recall_score as seq_recall_score,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DS_DIR = os.path.join(BASE_DIR, "datasets", "bc5cdr")
BASE_MODEL_DIR = os.path.join(BASE_DIR, "base_model")
CKPT_CLS_DIR = os.path.join(BASE_DIR, "checkpoints", "classifier")
CKPT_NER_DIR = os.path.join(BASE_DIR, "checkpoints", "ner")
EVAL_DIR = os.path.join(BASE_DIR, "evaluation")
CFG_DIR = os.path.join(BASE_DIR, "configs")
for d in [CKPT_CLS_DIR, CKPT_NER_DIR, EVAL_DIR, CFG_DIR]:
    os.makedirs(d, exist_ok=True)

SEED = 42
MAX_LEN = 96
BATCH_SIZE = 16
EPOCHS = 2
LR = 5e-4
TRAIN_LIMIT = 600
VAL_LIMIT = 200
TEST_LIMIT = 300

CLS_LABELS = ["general_biomedical", "disease_context", "chemical_or_combined"]


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_bc5cdr_split(filename: str, limit: int) -> List[Dict[str, Any]]:
    path = os.path.join(DS_DIR, filename)
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    rng = random.Random(SEED)
    rng.shuffle(rows)
    return rows[:limit]


def derive_cls_label(tags: List[int], id2label: Dict[int, str]) -> int:
    tag_strs = {id2label[t] for t in tags}
    has_dis = any("Disease" in s for s in tag_strs)
    has_chem = any("Chemical" in s for s in tag_strs)
    if has_chem:
        return 2
    if has_dis:
        return 1
    return 0


class ClsDataset(Dataset):
    def __init__(self, rows: List[Dict[str, Any]], tokenizer: Any, id2label: Dict[int, str]) -> None:
        self.texts = [" ".join(r["tokens"]) for r in rows]
        self.labels = [derive_cls_label(r["tags"], id2label) for r in rows]
        self.enc = tokenizer(
            self.texts,
            truncation=True,
            padding="max_length",
            max_length=MAX_LEN,
            return_tensors="pt",
        )

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        return {
            "input_ids": self.enc["input_ids"][idx],
            "attention_mask": self.enc["attention_mask"][idx],
            "labels": torch.tensor(self.labels[idx], dtype=torch.long),
        }


class NerDataset(Dataset):
    def __init__(self, rows: List[Dict[str, Any]], tokenizer: Any) -> None:
        self.encodings: List[Dict[str, torch.Tensor]] = []
        for r in rows:
            tokens = r["tokens"]
            tags = r["tags"]
            enc = tokenizer(
                tokens,
                is_split_into_words=True,
                truncation=True,
                padding="max_length",
                max_length=MAX_LEN,
                return_tensors="pt",
            )
            word_ids = enc.word_ids(batch_index=0)
            aligned_labels: List[int] = []
            prev_wid = None
            for wid in word_ids:
                if wid is None:
                    aligned_labels.append(-100)
                elif wid != prev_wid:
                    aligned_labels.append(int(tags[wid]))
                else:
                    aligned_labels.append(-100)
                prev_wid = wid
            self.encodings.append({
                "input_ids": enc["input_ids"].squeeze(0),
                "attention_mask": enc["attention_mask"].squeeze(0),
                "labels": torch.tensor(aligned_labels, dtype=torch.long),
            })

    def __len__(self) -> int:
        return len(self.encodings)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        return self.encodings[idx]


def freeze_lower_layers(model: torch.nn.Module, unfreeze_last_n: int = 2) -> None:
    """Freeze lower BERT layers for fast, reproducible CPU fine-tuning."""
    for name, param in model.named_parameters():
        if name.startswith("bert.embeddings") or name.startswith("bert.encoder.layer."):
            keep = False
            for idx in range(12 - unfreeze_last_n, 12):
                if f"bert.encoder.layer.{idx}." in name:
                    keep = True
                    break
            param.requires_grad = keep
        else:
            param.requires_grad = True


def train_classifier(tokenizer: Any, id2label: Dict[int, str], train_rows: List[Dict], val_rows: List[Dict], test_rows: List[Dict]) -> Dict[str, Any]:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_ds = ClsDataset(train_rows, tokenizer, id2label)
    val_ds = ClsDataset(val_rows, tokenizer, id2label)
    test_ds = ClsDataset(test_rows, tokenizer, id2label)

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE)
    test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE)

    label2id_cls = {lbl: i for i, lbl in enumerate(CLS_LABELS)}
    id2label_cls = {i: lbl for i, lbl in enumerate(CLS_LABELS)}

    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL_DIR,
        num_labels=len(CLS_LABELS),
        id2label=id2label_cls,
        label2id=label2id_cls,
    ).to(device)
    freeze_lower_layers(model, unfreeze_last_n=2)

    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=LR, weight_decay=0.01)
    best_val_f1 = -1.0
    history: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    for epoch in range(1, EPOCHS + 1):
        model.train()
        tr_loss = 0.0
        for batch in train_loader:
            optimizer.zero_grad()
            out = model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
                labels=batch["labels"].to(device),
            )
            out.loss.backward()
            optimizer.step()
            tr_loss += float(out.loss.item()) * len(batch["labels"])

        model.eval()
        val_preds, val_true = [], []
        with torch.no_grad():
            for batch in val_loader:
                logits = model(
                    input_ids=batch["input_ids"].to(device),
                    attention_mask=batch["attention_mask"].to(device),
                ).logits
                val_preds.extend(torch.argmax(logits, dim=1).cpu().tolist())
                val_true.extend(batch["labels"].tolist())
        val_f1 = float(f1_score(val_true, val_preds, average="macro", zero_division=0))
        val_acc = float(accuracy_score(val_true, val_preds))
        history.append({"epoch": epoch, "train_loss": round(tr_loss / len(train_ds), 4), "val_acc": round(val_acc, 4), "val_macro_f1": round(val_f1, 4)})
        if val_f1 >= best_val_f1:
            best_val_f1 = val_f1
            model.save_pretrained(CKPT_CLS_DIR)
            tokenizer.save_pretrained(CKPT_CLS_DIR)

    train_sec = round(time.perf_counter() - t0, 2)
    best_model = AutoModelForSequenceClassification.from_pretrained(CKPT_CLS_DIR).to(device)
    best_model.eval()
    t_inf0 = time.perf_counter()
    te_preds, te_true = [], []
    with torch.no_grad():
        for batch in test_loader:
            logits = best_model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
            ).logits
            te_preds.extend(torch.argmax(logits, dim=1).cpu().tolist())
            te_true.extend(batch["labels"].tolist())
    inf_sec = round(time.perf_counter() - t_inf0, 3)

    return {
        "task": "biomedical_text_classification",
        "base_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
        "dataset": "tner/bc5cdr (derived ground-truth sentence classes)",
        "hardware": str(device),
        "split_sizes": {"train": len(train_ds), "val": len(val_ds), "test": len(test_ds)},
        "class_labels": CLS_LABELS,
        "training_duration_sec": train_sec,
        "test_inference_sec": inf_sec,
        "history": history,
        "test_metrics": {
            "accuracy": round(float(accuracy_score(te_true, te_preds)), 4),
            "precision_macro": round(float(precision_score(te_true, te_preds, average="macro", zero_division=0)), 4),
            "recall_macro": round(float(recall_score(te_true, te_preds, average="macro", zero_division=0)), 4),
            "macro_f1": round(float(f1_score(te_true, te_preds, average="macro", zero_division=0)), 4),
            "weighted_f1": round(float(f1_score(te_true, te_preds, average="weighted", zero_division=0)), 4),
            "confusion_matrix": confusion_matrix(te_true, te_preds).tolist(),
            "per_class_report": sk_classification_report(te_true, te_preds, target_names=CLS_LABELS, output_dict=True, zero_division=0),
        },
    }


def train_ner(tokenizer: Any, label_map: Dict[str, int], train_rows: List[Dict], val_rows: List[Dict], test_rows: List[Dict]) -> Dict[str, Any]:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    id2label = {v: k for k, v in label_map.items()}
    train_ds = NerDataset(train_rows, tokenizer)
    val_ds = NerDataset(val_rows, tokenizer)
    test_ds = NerDataset(test_rows, tokenizer)

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE)
    test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE)

    model = AutoModelForTokenClassification.from_pretrained(
        BASE_MODEL_DIR,
        num_labels=len(label_map),
        id2label=id2label,
        label2id=label_map,
    ).to(device)
    freeze_lower_layers(model, unfreeze_last_n=2)

    optimizer = torch.optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=LR, weight_decay=0.01)
    best_val_f1 = -1.0
    history: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    def _eval_ner(mdl: Any, loader: DataLoader) -> Tuple[List[List[str]], List[List[str]]]:
        mdl.eval()
        y_true_seqs, y_pred_seqs = [], []
        with torch.no_grad():
            for batch in loader:
                logits = mdl(
                    input_ids=batch["input_ids"].to(device),
                    attention_mask=batch["attention_mask"].to(device),
                ).logits
                preds = torch.argmax(logits, dim=-1).cpu().numpy()
                golds = batch["labels"].numpy()
                for p_seq, g_seq in zip(preds, golds):
                    t_list, p_list = [], []
                    for p_id, g_id in zip(p_seq, g_seq):
                        if g_id != -100:
                            t_list.append(id2label[int(g_id)])
                            p_list.append(id2label[int(p_id)])
                    y_true_seqs.append(t_list)
                    y_pred_seqs.append(p_list)
        return y_true_seqs, y_pred_seqs

    for epoch in range(1, EPOCHS + 1):
        model.train()
        tr_loss = 0.0
        for batch in train_loader:
            optimizer.zero_grad()
            out = model(
                input_ids=batch["input_ids"].to(device),
                attention_mask=batch["attention_mask"].to(device),
                labels=batch["labels"].to(device),
            )
            out.loss.backward()
            optimizer.step()
            tr_loss += float(out.loss.item()) * len(batch["labels"])

        vt, vp = _eval_ner(model, val_loader)
        vf1 = float(seq_f1_score(vt, vp))
        history.append({"epoch": epoch, "train_loss": round(tr_loss / len(train_ds), 4), "val_entity_f1": round(vf1, 4)})
        if vf1 >= best_val_f1:
            best_val_f1 = vf1
            model.save_pretrained(CKPT_NER_DIR)
            tokenizer.save_pretrained(CKPT_NER_DIR)

    train_sec = round(time.perf_counter() - t0, 2)
    best_ner = AutoModelForTokenClassification.from_pretrained(CKPT_NER_DIR).to(device)
    t_inf0 = time.perf_counter()
    tt, tp = _eval_ner(best_ner, test_loader)
    inf_sec = round(time.perf_counter() - t_inf0, 3)

    return {
        "task": "biomedical_ner_bio",
        "base_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
        "dataset": "tner/bc5cdr",
        "hardware": str(device),
        "split_sizes": {"train": len(train_ds), "val": len(val_ds), "test": len(test_ds)},
        "labels": list(label_map.keys()),
        "training_duration_sec": train_sec,
        "test_inference_sec": inf_sec,
        "history": history,
        "test_metrics": {
            "entity_precision": round(float(seq_precision_score(tt, tp)), 4),
            "entity_recall": round(float(seq_recall_score(tt, tp)), 4),
            "entity_f1": round(float(seq_f1_score(tt, tp)), 4),
            "classification_report": seq_classification_report(tt, tp, output_dict=True, zero_division=0),
        },
    }


def main() -> None:
    set_seed(SEED)
    with open(os.path.join(DS_DIR, "label.json"), "r", encoding="utf-8") as f:
        label_map = json.load(f)
    id2label = {int(v): k for k, v in label_map.items()}

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL_DIR)
    train_rows = load_bc5cdr_split("train.json", TRAIN_LIMIT)
    val_rows = load_bc5cdr_split("valid.json", VAL_LIMIT)
    test_rows = load_bc5cdr_split("test.json", TEST_LIMIT)

    print("Training PubMedBERT Sequence Classifier...", flush=True)
    cls_eval = train_classifier(tokenizer, id2label, train_rows, val_rows, test_rows)
    print("CLS_TEST_METRICS:", cls_eval["test_metrics"]["accuracy"], "macro_f1:", cls_eval["test_metrics"]["macro_f1"], flush=True)

    print("Training PubMedBERT BIO NER...", flush=True)
    ner_eval = train_ner(tokenizer, label_map, train_rows, val_rows, test_rows)
    print("NER_TEST_METRICS:", ner_eval["test_metrics"]["entity_precision"], ner_eval["test_metrics"]["entity_recall"], ner_eval["test_metrics"]["entity_f1"], flush=True)

    with open(os.path.join(EVAL_DIR, "classification_eval.json"), "w", encoding="utf-8") as f:
        json.dump(cls_eval, f, indent=2, default=int)
    with open(os.path.join(EVAL_DIR, "ner_eval.json"), "w", encoding="utf-8") as f:
        json.dump(ner_eval, f, indent=2, default=int)
    with open(os.path.join(CFG_DIR, "training_config.json"), "w", encoding="utf-8") as f:
        json.dump({
            "base_model": "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext",
            "license": "MIT",
            "dataset": "tner/bc5cdr (BioCreative V CDR)",
            "seed": SEED,
            "max_length": MAX_LEN,
            "batch_size": BATCH_SIZE,
            "epochs": EPOCHS,
            "learning_rate": LR,
            "unfrozen_encoder_layers": 2,
            "train_limit": TRAIN_LIMIT,
            "val_limit": VAL_LIMIT,
            "test_limit": TEST_LIMIT,
        }, f, indent=2)
    print("ALL PUBMEDBERT TRAINING & EVALUATION SAVED", flush=True)


if __name__ == "__main__":
    main()
