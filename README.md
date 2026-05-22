# 🌿 Plant Disease Detection System

A deep learning-based web application for detecting plant diseases from leaf images using TensorFlow/Keras. This project provides a REST API and an interactive web UI for real-time disease prediction with treatment recommendations.

**Tech Stack:** Python, TensorFlow/Keras, OpenCV, Flask, REST APIs, Docker

---

## 🎯 Features

- **Web UI** — Beautiful, responsive interface for uploading leaf images and viewing predictions
- **REST API** — Comprehensive endpoints for predictions, health checks, and statistics
- **Disease Detection** — Classify plant diseases: healthy, early blight, late blight
- **Treatment Guidance** — Get recommended treatments for identified diseases
- **Transfer Learning** — MobileNetV2-based model for fast, accurate predictions
- **Real-time Predictions** — Confidence scores for each prediction
- **Prediction History** — Track and analyze all predictions
- **Logging & Monitoring** — Comprehensive logging and health check endpoints
- **Docker Support** — Easy containerization and deployment

---

## 📁 Project Structure

```
project.hema/
├── app.py                 # Flask REST API with web UI
├── config.py             # Configuration settings
├── requirements.txt      # Dependencies
├── Dockerfile            # Docker setup
├── docker-compose.yml    # Docker Compose
├── model/
│   ├── inference.py      # Model inference wrapper
│   └── model.h5          # Trained model (add here)
├── utils/
│   ├── preprocess.py     # Image preprocessing
│   └── generate_data.py  # Sample dataset generator
├── scripts/
│   └── train.py          # Training script
├── static/
│   ├── index.html        # Web UI
│   └── uploads/          # Uploaded images
└── logs/                 # Application logs
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

Open http://localhost:5000 in your browser.

### 3. Using Docker
```bash
docker-compose up
```

---

## 🎨 Web UI

- **Upload images** — Drag & drop or click to upload
- **Get predictions** — Real-time disease classification
- **View treatments** — Get actionable treatment recommendations
- **Track history** — See all past predictions

---

## 🔌 API Endpoints

### POST `/predict`
Predict disease from image.
```bash
curl -X POST -F "file=@leaf.jpg" http://127.0.0.1:5000/predict
```

### GET `/health`
Health check.
```bash
curl http://127.0.0.1:5000/health
```

### GET `/info`
System information.
```bash
curl http://127.0.0.1:5000/info
```

### GET `/stats`
Prediction statistics.
```bash
curl http://127.0.0.1:5000/stats
```

### GET `/predictions`
Prediction history.
```bash
curl http://127.0.0.1:5000/predictions?limit=10
```

---

## 🧠 Training a Model

### Generate Sample Dataset
```bash
python utils/generate_data.py --samples 50
```

### Train Model
```bash
python scripts/train.py
```

Model will be saved to `model/model.h5`.

---

## ⚙️ Configuration

Edit `config.py` or set environment variables:
```bash
export FLASK_DEBUG=True
export PORT=5001
export MODEL_PATH=model/custom_model.h5
python app.py
```

---

## 🐳 Docker

```bash
# Build
docker build -t plant-disease-detection .

# Run
docker run -p 5000:5000 plant-disease-detection

# Docker Compose
docker-compose up -d
```

---

## 📖 Documentation

- Full API documentation in code comments
- Model training guide in `scripts/train.py`
- Configuration options in `config.py`
- Sample data generation in `utils/generate_data.py`

---

**Made with ❤️ for agricultural AI**
