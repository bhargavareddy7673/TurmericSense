import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization
from tensorflow.keras.models import Model
from tensorflow.keras.regularizers import l2

def build_mobilenetv2_classifier(
    num_classes=5,
    input_shape=(224, 224, 3),
    dropout_rate=0.4,
    l2_reg=1e-4,
    initial_learning_rate=1e-3
):
    """
    Constructs a transfer-learning classifier using MobileNetV2 pretrained on ImageNet.
    Initially, the base feature extractor is frozen for top-head warmup (Phase 1).
    """
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=input_shape
    )
    
    # Freeze all layers in the base model for Phase 1
    base_model.trainable = False
    
    inputs = base_model.input
    x = base_model.output
    x = GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = BatchNormalization(name="head_batch_norm")(x)
    x = Dense(256, activation="relu", kernel_regularizer=l2(l2_reg), name="dense_256")(x)
    x = Dropout(dropout_rate, name="head_dropout")(x)
    outputs = Dense(num_classes, activation="softmax", dtype="float32", name="predictions")(x)
    
    model = Model(inputs=inputs, outputs=outputs, name="TurmericSense_MobileNetV2")
    
    optimizer = tf.keras.optimizers.Adam(learning_rate=initial_learning_rate)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.SparseCategoricalCrossentropy(),
        metrics=[
            tf.keras.metrics.SparseCategoricalAccuracy(name="accuracy"),
            tf.keras.metrics.SparseTopKCategoricalAccuracy(k=2, name="top_2_accuracy")
        ]
    )
    
    return model, base_model

def configure_for_fine_tuning(model, base_model_name_or_index=100, fine_tune_lr=1e-5):
    """
    Unfreezes top layers of MobileNetV2 for Phase 2 fine-tuning.
    Keeps BatchNormalization layers frozen to protect learned statistics.
    """
    # Locate base model layers
    # In standard Keras functional model, layers 0 to N belong to the backbone
    # MobileNetV2 has 154 layers
    total_layers = len(model.layers)
    unfreeze_from = max(0, total_layers - 55)  # Fine-tune the top ~50 backbone layers + head
    
    print(f"[Model] Unfreezing layers from index {unfreeze_from} to {total_layers} (Total: {total_layers})")
    for i, layer in enumerate(model.layers):
        if i >= unfreeze_from:
            # Keep BatchNorm frozen even during fine-tuning
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False
            else:
                layer.trainable = True
        else:
            layer.trainable = False
            
    optimizer = tf.keras.optimizers.Adam(learning_rate=fine_tune_lr)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.SparseCategoricalCrossentropy(),
        metrics=[
            tf.keras.metrics.SparseCategoricalAccuracy(name="accuracy"),
            tf.keras.metrics.SparseTopKCategoricalAccuracy(k=2, name="top_2_accuracy")
        ]
    )
    
    trainable_count = sum(tf.keras.backend.count_params(w) for w in model.trainable_weights)
    non_trainable_count = sum(tf.keras.backend.count_params(w) for w in model.non_trainable_weights)
    print(f"[Model] Fine-tuning params: Trainable={trainable_count:,} | Non-trainable={non_trainable_count:,}")
    return model

if __name__ == "__main__":
    m, _ = build_mobilenetv2_classifier()
    m.summary(show_trainable=True)
