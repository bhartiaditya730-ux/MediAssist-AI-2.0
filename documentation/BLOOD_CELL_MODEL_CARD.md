# Blood Cell 8-Class Model Card (`BLOOD_CELL_MODEL_CARD.md`)

- **Model Name:** Blood Cell 8-Class Image Classifier (`mlp_classifier` candidate)
- **Task:** Multiclass microscopic peripheral blood cell image classification (`basophil`, `eosinophil`, `erythroblast`, `ig`, `lymphocyte`, `monocyte`, `neutrophil`, `platelet`)
- **Input:** `64×64` RGB JPEG/PNG/BMP image → `278`-dimensional stateless feature vector (RGB/HSV 16-bin histograms, 4×4 spatial grid RGB mean/std, center 32×32 mean/std, 8×8 grayscale & 4×4 gradient edge energy) → `StandardScaler` fitted strictly on training split (`n=11,952`).
- **Untouched Test Performance (`n=2,562`):** Accuracy `0.9075`, Macro F1 `0.8983`, Macro Precision `0.8984`, Macro Recall `0.8985`.
- **Intended Use & Limitations:** Academic & educational demonstration inside MediAssist AI's isolated sandbox (`experiments/user_projects/blood_cell_classification/`). Not clinically validated and must never be used for leukemia/cancer diagnosis.
