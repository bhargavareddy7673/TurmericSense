import os
os.environ.setdefault("KERAS_HOME", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".keras"))

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from src.dataset import get_datasets, MANIFESTS_DIR

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")

def plot_confusion_matrices(cm, class_names, raw_output_path, norm_output_path):
    """Plots and saves both raw count and normalized confusion matrices."""
    # 1. Raw Count Matrix
    plt.figure(figsize=(9, 7))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        cbar=True,
        square=True
    )
    plt.title("TurmericSense - Confusion Matrix (Test Set Counts)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Predicted Class", fontsize=11, fontweight="bold")
    plt.ylabel("Actual Class", fontsize=11, fontweight="bold")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(raw_output_path, dpi=300)
    plt.close()
    
    # 2. Normalized Matrix (Recall / Sensitivity per class)
    cm_norm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
    plt.figure(figsize=(9, 7))
    sns.heatmap(
        cm_norm,
        annot=True,
        fmt=".2%",
        cmap="Greens",
        xticklabels=class_names,
        yticklabels=class_names,
        cbar=True,
        square=True
    )
    plt.title("TurmericSense - Normalized Confusion Matrix (Recall %)", fontsize=13, fontweight="bold", pad=12)
    plt.xlabel("Predicted Class", fontsize=11, fontweight="bold")
    plt.ylabel("Actual Class", fontsize=11, fontweight="bold")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(norm_output_path, dpi=300)
    plt.close()
    print(f"[Evaluation] Saved confusion matrix plots to:\n   - {raw_output_path}\n   - {norm_output_path}")

def run_evaluation(
    model_path=os.path.join(MODELS_DIR, "best_mobilenetv2.keras"),
    manifests_dir=MANIFESTS_DIR,
    reports_dir=REPORTS_DIR
):
    os.makedirs(reports_dir, exist_ok=True)
    raw_cm_path = os.path.join(reports_dir, "confusion_matrix.png")
    norm_cm_path = os.path.join(reports_dir, "confusion_matrix_normalized.png")
    metrics_json_path = os.path.join(reports_dir, "evaluation_metrics.json")
    
    print("=" * 60)
    print("           TURMERICSENSE MODEL EVALUATION ON TEST SET")
    print("=" * 60)
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found at: {model_path}. Train the model first.")
        
    # Load dataset manifests
    _, _, test_ds, _, _, test_df, idx_to_class = get_datasets(manifests_dir=manifests_dir)
    class_names = [idx_to_class[i] for i in range(len(idx_to_class))]
    
    print(f"[Evaluation] Loading trained best model: {model_path}")
    model = tf.keras.models.load_model(model_path)
    
    # Generate predictions
    print(f"[Evaluation] Running inference on {len(test_df)} test samples...")
    y_prob = model.predict(test_ds, verbose=1)
    y_pred = np.argmax(y_prob, axis=1)
    y_true = test_df["label"].values
    
    # Calculate Metrics
    test_acc = accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(y_true, y_pred, average="macro")
    weighted_f1 = f1_score(y_true, y_pred, average="weighted")
    
    report_dict = classification_report(
        y_true,
        y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0
    )
    
    cm = confusion_matrix(y_true, y_pred)
    
    # Part-based analysis (Leaf vs Rhizome)
    leaf_indices = [idx_to_class[i] for i in range(len(class_names)) if "leaf" in idx_to_class[i].lower()]
    rhizome_indices = [idx_to_class[i] for i in range(len(class_names)) if "root" in idx_to_class[i].lower() or "rhizome" in idx_to_class[i].lower()]
    
    # Cross-category error check
    cross_category_errors = 0
    for true_idx, pred_idx in zip(y_true, y_pred):
        true_part = "Leaf" if "leaf" in idx_to_class[true_idx].lower() else "Rhizome"
        pred_part = "Leaf" if "leaf" in idx_to_class[pred_idx].lower() else "Rhizome"
        if true_part != pred_part:
            cross_category_errors += 1
            
    print("\n" + "=" * 50)
    print("                OVERALL TEST RESULTS")
    print("=" * 50)
    print(f"  Test Accuracy:     {test_acc * 100:.2f}%")
    print(f"  Macro F1-Score:    {macro_f1 * 100:.2f}%")
    print(f"  Weighted F1-Score: {weighted_f1 * 100:.2f}%")
    print(f"  Cross-Category Confusions (Leaf <-> Rhizome): {cross_category_errors} / {len(test_df)}")
    
    print("\n" + "=" * 50)
    print("            PER-CLASS PERFORMANCE BREAKDOWN")
    print("=" * 50)
    print(f"{'Class Name':<24} | {'Precision':<9} | {'Recall':<9} | {'F1-Score':<9} | {'Support':<7}")
    print("-" * 68)
    for cname in class_names:
        metrics = report_dict[cname]
        print(f"{cname:<24} | {metrics['precision']*100:8.2f}% | {metrics['recall']*100:8.2f}% | {metrics['f1-score']*100:8.2f}% | {int(metrics['support']):<7}")
    print("-" * 68)
    
    # Plot matrices
    plot_confusion_matrices(cm, class_names, raw_cm_path, norm_cm_path)
    
    # Save structured results
    evaluation_summary = {
        "test_samples": len(test_df),
        "overall_accuracy": float(test_acc),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
        "cross_category_confusions": cross_category_errors,
        "per_class_metrics": {
            cname: {
                "precision": float(report_dict[cname]["precision"]),
                "recall": float(report_dict[cname]["recall"]),
                "f1_score": float(report_dict[cname]["f1-score"]),
                "support": int(report_dict[cname]["support"])
            }
            for cname in class_names
        },
        "confusion_matrix": cm.tolist(),
        "class_order": class_names
    }
    
    with open(metrics_json_path, "w") as f:
        json.dump(evaluation_summary, f, indent=2)
    print(f"[Evaluation] Full evaluation report saved to: {metrics_json_path}")
    return evaluation_summary

if __name__ == "__main__":
    run_evaluation()
