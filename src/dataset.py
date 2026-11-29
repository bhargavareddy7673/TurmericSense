import os
os.environ.setdefault("KERAS_HOME", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".keras"))

import hashlib
import json
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

DATASET_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dataset")
MANIFESTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manifests")
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
RANDOM_STATE = 42

def compute_sha256(filepath):
    """Computes SHA-256 hash of a file."""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def scan_and_split_dataset(dataset_dir=DATASET_ROOT, manifests_dir=MANIFESTS_DIR, test_size=0.15, val_size=0.15):
    """
    Scans the dataset directory, detects and filters duplicate files without modifying the originals,
    and produces stratified train, validation, and test splits saved as CSV manifests.
    """
    os.makedirs(manifests_dir, exist_ok=True)
    
    classes = [d for d in os.listdir(dataset_dir) if os.path.isdir(os.path.join(dataset_dir, d)) and not d.startswith('.')]
    classes.sort()
    
    class_to_idx = {cls_name: idx for idx, cls_name in enumerate(classes)}
    idx_to_class = {idx: cls_name for idx, cls_name in enumerate(classes)}
    
    # Identify plant part metadata (Leaf vs Rhizome)
    class_metadata = {}
    for cls_name, idx in class_to_idx.items():
        is_leaf = "leaf" in cls_name.lower()
        class_metadata[cls_name] = {
            "index": idx,
            "category": "Leaf" if is_leaf else "Rhizome",
            "is_diseased": "healthy" not in cls_name.lower()
        }
        
    records = []
    seen_hashes = {}
    excluded_duplicates = []
    
    for cls_name in classes:
        cls_dir = os.path.join(dataset_dir, cls_name)
        for fname in sorted(os.listdir(cls_dir)):
            if fname.startswith('.') or not fname.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            
            fpath = os.path.join(cls_dir, fname)
            fhash = compute_sha256(fpath)
            
            if fhash in seen_hashes:
                excluded_duplicates.append({
                    "excluded_file": fname,
                    "excluded_path": fpath,
                    "duplicate_of_file": seen_hashes[fhash]["filename"],
                    "duplicate_of_path": seen_hashes[fhash]["filepath"],
                    "class_name": cls_name,
                    "sha256": fhash
                })
            else:
                seen_hashes[fhash] = {
                    "filename": fname,
                    "filepath": fpath,
                    "class_name": cls_name
                }
                records.append({
                    "filename": fname,
                    "filepath": fpath,
                    "relative_path": os.path.join(cls_name, fname),
                    "class_name": cls_name,
                    "label": class_to_idx[cls_name],
                    "part": class_metadata[cls_name]["category"],
                    "sha256": fhash
                })
                
    df = pd.DataFrame(records)
    print(f"[Dataset] Total files scanned: {len(df) + len(excluded_duplicates)}")
    print(f"[Dataset] Excluded duplicates (retained first occurrence): {len(excluded_duplicates)}")
    for item in excluded_duplicates:
        print(f"   -> Excluded: {item['excluded_file']} (Duplicate of {item['duplicate_of_file']})")
    print(f"[Dataset] Clean unique samples for workflow: {len(df)}")
    
    # Stratified Split: First split off test set, then validation set from remainder
    train_val_df, test_df = train_test_split(
        df,
        test_size=test_size,
        stratify=df["label"],
        random_state=RANDOM_STATE
    )
    
    # Adjust val_size relative to the remaining train_val subset
    relative_val_size = val_size / (1.0 - test_size)
    train_df, val_df = train_test_split(
        train_val_df,
        test_size=relative_val_size,
        stratify=train_val_df["label"],
        random_state=RANDOM_STATE
    )
    
    # Save CSV manifests
    train_csv = os.path.join(manifests_dir, "train.csv")
    val_csv = os.path.join(manifests_dir, "val.csv")
    test_csv = os.path.join(manifests_dir, "test.csv")
    
    train_df.to_csv(train_csv, index=False)
    val_df.to_csv(val_csv, index=False)
    test_df.to_csv(test_csv, index=False)
    
    # Save class indices & metadata
    mapping_path = os.path.join(manifests_dir, "class_indices.json")
    with open(mapping_path, "w") as f:
        json.dump({
            "class_to_idx": class_to_idx,
            "idx_to_class": idx_to_class,
            "class_metadata": class_metadata
        }, f, indent=2)
        
    summary = {
        "total_original_files": len(df) + len(excluded_duplicates),
        "excluded_duplicates": excluded_duplicates,
        "clean_total_samples": len(df),
        "train_samples": len(train_df),
        "val_samples": len(val_df),
        "test_samples": len(test_df),
        "class_distribution": {
            cls_name: {
                "train": int((train_df["class_name"] == cls_name).sum()),
                "val": int((val_df["class_name"] == cls_name).sum()),
                "test": int((test_df["class_name"] == cls_name).sum()),
                "total": int((df["class_name"] == cls_name).sum())
            }
            for cls_name in classes
        }
    }
    
    summary_path = os.path.join(manifests_dir, "dataset_summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
        
    print(f"[Dataset] Manifests generated in {manifests_dir}:")
    print(f"   Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}")
    return train_df, val_df, test_df, class_to_idx, idx_to_class

def load_image(filepath, label):
    """Reads, decodes, and resizes an image."""
    img_bytes = tf.io.read_file(filepath)
    img = tf.image.decode_jpeg(img_bytes, channels=3)
    img = tf.image.resize(img, IMAGE_SIZE)
    img = preprocess_input(img)  # MobileNetV2 expects [-1, 1] range
    return img, label

def get_data_augmentation():
    """Returns data augmentation layers to apply exclusively to training images."""
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal_and_vertical"),
        tf.keras.layers.RandomRotation(0.15),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomContrast(0.1),
    ], name="training_augmentation")

def resolve_filepath(row):
    """Portably resolves file paths across different operating systems and root folders."""
    fpath = row.get("filepath", "")
    if isinstance(fpath, str) and os.path.exists(fpath):
        return fpath
    rel_path = row.get("relative_path", "")
    if isinstance(rel_path, str) and rel_path:
        candidate = os.path.join(DATASET_ROOT, rel_path)
        if os.path.exists(candidate):
            return candidate
    fname = row.get("filename", "")
    cname = row.get("class_name", "")
    if fname and cname:
        candidate = os.path.join(DATASET_ROOT, cname, fname)
        if os.path.exists(candidate):
            return candidate
    return fpath

def create_tf_dataset(df, is_training=False, batch_size=BATCH_SIZE):
    """Constructs an optimized tf.data.Dataset pipeline with portable path resolution."""
    filepaths = [resolve_filepath(row) for _, row in df.iterrows()]
    labels = df["label"].values.astype(np.int32)
    
    ds = tf.data.Dataset.from_tensor_slices((filepaths, labels))
    ds = ds.map(load_image, num_parallel_calls=tf.data.AUTOTUNE)
    
    if is_training:
        ds = ds.shuffle(buffer_size=min(len(df), 1000), seed=RANDOM_STATE)
        augmentation = get_data_augmentation()
        ds = ds.map(lambda x, y: (augmentation(x, training=True), y), num_parallel_calls=tf.data.AUTOTUNE)
        
    ds = ds.batch(batch_size)
    ds = ds.prefetch(tf.data.AUTOTUNE)
    return ds

def get_datasets(manifests_dir=MANIFESTS_DIR, batch_size=BATCH_SIZE):
    """Loads manifests and returns train, val, and test tf.data.Datasets."""
    train_csv = os.path.join(manifests_dir, "train.csv")
    val_csv = os.path.join(manifests_dir, "val.csv")
    test_csv = os.path.join(manifests_dir, "test.csv")
    mapping_path = os.path.join(manifests_dir, "class_indices.json")
    
    if not (os.path.exists(train_csv) and os.path.exists(val_csv) and os.path.exists(test_csv)):
        train_df, val_df, test_df, _, idx_to_class = scan_and_split_dataset(manifests_dir=manifests_dir)
    else:
        train_df = pd.read_csv(train_csv)
        val_df = pd.read_csv(val_csv)
        test_df = pd.read_csv(test_csv)
        with open(mapping_path, "r") as f:
            mapping = json.load(f)
            idx_to_class = {int(k): v for k, v in mapping["idx_to_class"].items()}
            
    train_ds = create_tf_dataset(train_df, is_training=True, batch_size=batch_size)
    val_ds = create_tf_dataset(val_df, is_training=False, batch_size=batch_size)
    test_ds = create_tf_dataset(test_df, is_training=False, batch_size=batch_size)
    
    return train_ds, val_ds, test_ds, train_df, val_df, test_df, idx_to_class

if __name__ == "__main__":
    scan_and_split_dataset()
