import os
os.environ.setdefault("KERAS_HOME", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".keras"))

import json
import matplotlib.pyplot as plt
import tensorflow as tf
from src.dataset import get_datasets, MANIFESTS_DIR
from src.model import build_mobilenetv2_classifier, configure_for_fine_tuning

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")

def plot_and_save_history(history_combined, output_path):
    """Plots training and validation accuracy and loss curves."""
    epochs = range(1, len(history_combined["accuracy"]) + 1)
    
    plt.figure(figsize=(14, 5))
    
    # Accuracy Plot
    plt.subplot(1, 2, 1)
    plt.plot(epochs, history_combined["accuracy"], "b-o", label="Training Accuracy", markersize=4)
    plt.plot(epochs, history_combined["val_accuracy"], "g-s", label="Validation Accuracy", markersize=4)
    if "phase2_start" in history_combined:
        plt.axvline(x=history_combined["phase2_start"], color="r", linestyle="--", label="Fine-Tuning Start")
    plt.title("TurmericSense - Accuracy vs Epochs", fontsize=13, fontweight="bold")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.ylim([0.0, 1.02])
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(loc="lower right")
    
    # Loss Plot
    plt.subplot(1, 2, 2)
    plt.plot(epochs, history_combined["loss"], "b-o", label="Training Loss", markersize=4)
    plt.plot(epochs, history_combined["val_loss"], "g-s", label="Validation Loss", markersize=4)
    if "phase2_start" in history_combined:
        plt.axvline(x=history_combined["phase2_start"], color="r", linestyle="--", label="Fine-Tuning Start")
    plt.title("TurmericSense - Loss vs Epochs", fontsize=13, fontweight="bold")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(loc="upper right")
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[Training] Saved training curves to: {output_path}")

def export_to_tflite(keras_model_path, tflite_path):
    """Exports the best Keras model to TensorFlow Lite format for edge field deployment."""
    print(f"[Export] Converting {keras_model_path} to TFLite...")
    model = tf.keras.models.load_model(keras_model_path)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    
    with open(tflite_path, "wb") as f:
        f.write(tflite_model)
        
    size_mb = len(tflite_model) / (1024 * 1024)
    print(f"[Export] Successfully generated TFLite model at {tflite_path} ({size_mb:.2f} MB)")
    
    # Verify TFLite model can be loaded by interpreter
    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    print(f"[Export] Verified TFLite Interpreter: Input shape={input_details[0]['shape']}, Output shape={output_details[0]['shape']}")

def train_pipeline(
    phase1_epochs=12,
    phase2_epochs=15,
    batch_size=32,
    manifests_dir=MANIFESTS_DIR,
    models_dir=MODELS_DIR,
    reports_dir=REPORTS_DIR
):
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    
    best_model_path = os.path.join(models_dir, "best_mobilenetv2.keras")
    history_json_path = os.path.join(reports_dir, "training_history.json")
    curves_png_path = os.path.join(reports_dir, "training_curves.png")
    tflite_path = os.path.join(models_dir, "mobilenetv2_turmeric.tflite")
    
    print("=" * 60)
    print("           TURMERICSENSE MOBILENETV2 TRAINING PIPELINE")
    print("=" * 60)
    
    # 1. Load data
    train_ds, val_ds, test_ds, train_df, val_df, test_df, idx_to_class = get_datasets(
        manifests_dir=manifests_dir,
        batch_size=batch_size
    )
    print(f"[Data] Training batches: {len(train_ds)}, Validation batches: {len(val_ds)}, Test batches: {len(test_ds)}")
    
    # 2. Build model
    num_classes = len(idx_to_class)
    model, base_model = build_mobilenetv2_classifier(num_classes=num_classes)
    
    # Callbacks for Phase 1
    checkpoint_cb = tf.keras.callbacks.ModelCheckpoint(
        filepath=best_model_path,
        monitor="val_accuracy",
        save_best_only=True,
        mode="max",
        verbose=1
    )
    
    early_stop_phase1 = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True,
        verbose=1
    )
    
    reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=3,
        min_lr=1e-6,
        verbose=1
    )
    
    # 3. Phase 1: Train Head
    print("\n" + "=" * 50)
    print(f"  PHASE 1: Feature Extractor Frozen (Epochs 1-{phase1_epochs})")
    print("=" * 50)
    history_phase1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=phase1_epochs,
        callbacks=[checkpoint_cb, early_stop_phase1, reduce_lr]
    )
    
    # 4. Phase 2: Fine-Tuning
    actual_phase1_epochs = len(history_phase1.history["loss"])
    print("\n" + "=" * 50)
    print(f"  PHASE 2: Fine-Tuning Top Layers (Epochs {actual_phase1_epochs + 1}-{actual_phase1_epochs + phase2_epochs})")
    print("=" * 50)
    
    # Load best checkpoint weights before unfreezing
    model.load_weights(best_model_path)
    model = configure_for_fine_tuning(model, fine_tune_lr=1e-5)
    
    early_stop_phase2 = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True,
        verbose=1
    )
    
    history_phase2 = model.fit(
        train_ds,
        validation_data=val_ds,
        initial_epoch=actual_phase1_epochs,
        epochs=actual_phase1_epochs + phase2_epochs,
        callbacks=[checkpoint_cb, early_stop_phase2, reduce_lr]
    )
    
    # 5. Merge History
    combined_history = {
        "accuracy": history_phase1.history["accuracy"] + history_phase2.history["accuracy"],
        "val_accuracy": history_phase1.history["val_accuracy"] + history_phase2.history["val_accuracy"],
        "loss": history_phase1.history["loss"] + history_phase2.history["loss"],
        "val_loss": history_phase1.history["val_loss"] + history_phase2.history["val_loss"],
        "phase2_start": actual_phase1_epochs
    }
    
    with open(history_json_path, "w") as f:
        json.dump(combined_history, f, indent=2)
    print(f"\n[Training] Saved training history to: {history_json_path}")
    
    plot_and_save_history(combined_history, curves_png_path)
    
    # 6. Export best model to TFLite
    export_to_tflite(best_model_path, tflite_path)
    
    print("\n" + "=" * 50)
    print("  TRAINING PIPELINE COMPLETE")
    print("=" * 50)
    return best_model_path

if __name__ == "__main__":
    train_pipeline()
