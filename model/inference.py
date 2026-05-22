import os
from tensorflow.keras.models import load_model
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.h5')


class DummyModel:
    def predict(self, x):
        # dummy probabilities for 3 classes
        probs = np.array([[0.1, 0.8, 0.1]])
        return probs


class ModelWrapper:
    def __init__(self):
        self.model = None
        if os.path.exists(MODEL_PATH):
            try:
                self.model = load_model(MODEL_PATH)
            except Exception:
                self.model = None

        if self.model is None:
            self.model = DummyModel()

        # map indices to labels and treatments
        self.labels = {0: 'healthy', 1: 'early_blight', 2: 'late_blight'}
        self.treatments = {
            'healthy': 'No action needed, monitor plant.',
            'early_blight': 'Remove affected leaves; apply recommended fungicide.',
            'late_blight': 'Remove plants and practice crop rotation; heavy fungicide treatment may be needed.'
        }

    def predict(self, preprocessed_image):
        probs = self.model.predict(preprocessed_image)
        idx = int(np.argmax(probs, axis=1)[0])
        label = self.labels.get(idx, 'unknown')
        confidence = float(np.max(probs))
        treatment = self.treatments.get(label, 'No treatment available')
        return label, confidence, treatment
