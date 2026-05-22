import cv2
import numpy as np

TARGET_SIZE = (224, 224)


def preprocess_image(path):
    img = cv2.imread(path)
    if img is None:
        raise ValueError('Unable to read image')
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, TARGET_SIZE)
    img = img.astype('float32') / 255.0
    img = np.expand_dims(img, axis=0)
    return img
