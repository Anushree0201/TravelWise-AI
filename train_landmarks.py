"""Optional ResNet50 landmark trainer. Requires the original image dataset.
Expected folders: data/landmark_images/train/<class>/* and test/<class>/*.
"""
from pathlib import Path
import json
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import ResNet50
from tensorflow.keras.applications.resnet50 import preprocess_input

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'/'landmark_images'
TRAIN=DATA/'train'; TEST=DATA/'test'
OUT=ROOT/'models'; OUT.mkdir(exist_ok=True)
if not TRAIN.is_dir() or not TEST.is_dir():
    raise SystemExit('Landmark dataset missing. Restore data/landmark_images/train and test, each with one subfolder per landmark class.')
IMG=(128,128); BATCH=32
train=tf.keras.utils.image_dataset_from_directory(TRAIN,image_size=IMG,batch_size=BATCH,label_mode='int',seed=42)
test=tf.keras.utils.image_dataset_from_directory(TEST,image_size=IMG,batch_size=BATCH,shuffle=False,label_mode='int')
classes=train.class_names
if classes != test.class_names: raise SystemExit('Train/test class folders differ.')
base=ResNet50(weights='imagenet',include_top=False,input_shape=(*IMG,3)); base.trainable=False
model=models.Sequential([layers.Input(shape=(*IMG,3)),layers.Lambda(preprocess_input),base,
    layers.GlobalAveragePooling2D(),layers.Dense(256,activation='relu'),layers.Dropout(.5),
    layers.Dense(len(classes),activation='softmax')])
model.compile(optimizer=tf.keras.optimizers.Adam(1e-4),loss='sparse_categorical_crossentropy',metrics=['accuracy'])
model.fit(train,validation_data=test,epochs=10)
model.save(OUT/'landmark_resnet50_model.keras')
(OUT/'landmark_classes.json').write_text(json.dumps(classes,indent=2),encoding='utf-8')
print('Saved landmark model and labels.')
