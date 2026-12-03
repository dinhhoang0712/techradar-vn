# PhoBERT evaluation audit

- Source: `services/crawler/tools/labeling/output_data/raw_data_merged_label.json`; raw labeled titles and content are intentionally not exported because they may contain personal data.
- Existing merged JSON contains `284` labeled samples; observed class counts: `{"0": 74, "1": 210}`.
- Existing stored evaluation summary: `{"model_path": "tests\\phobert_title_classifier_best", "threshold": 0.5, "total_posts": 284, "evaluated_labeled_samples": 284, "unlabeled_or_invalid_samples": 0, "confusion_matrix": {"tp": 180, "fp": 10, "tn": 64, "fn": 30}, "metrics": {"accuracy": 0.859155, "precision_it": 0.947368, "recall_it": 0.857143, "f1_it": 0.9}}`.
- The stored summary reports threshold 0.5, confusion matrix and aggregate metrics; they are historical file contents, not recalculated in this audit.
- Fine-tuned model directory referenced by the summary (`tests/phobert_title_classifier_best`) is NOT_FOUND in the workspace. Training metadata and train/validation/test split are NOT_FOUND.
- Threshold sweep artifact/result is NOT_FOUND. The helper script can run a sweep, but it was not run here.
- Current crawler source audit: the evaluation utilities live under `services/crawler/tools/labeling/`; no evidence was found that the PhoBERT model is invoked by the active ingestion code in this workspace. Runtime crawler is stopped.
- Important safety note: `evaluate_phobert_title.py` writes predictions and an evaluation summary back to its input JSON path. It was not executed.
