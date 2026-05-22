import os
import logging
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from datetime import datetime

# Configure TensorFlow environment before import
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from utils.preprocess import preprocess_image
from model.inference import ModelWrapper
from config import *

# Setup logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='/static')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize model and prediction storage
model = ModelWrapper()
predictions_log = []

logger.info("Plant Disease Detection System started")


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve the web UI"""
    return send_from_directory('static', 'index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Predict disease from uploaded image"""
    try:
        if 'file' not in request.files:
            logger.warning("Request missing file part")
            return jsonify({'error': 'No file part'}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("Empty filename")
            return jsonify({'error': 'No selected file'}), 400

        if not allowed_file(file.filename):
            logger.warning(f"Invalid file type: {file.filename}")
            return jsonify({'error': 'Invalid file type. Allowed: ' + ', '.join(ALLOWED_EXTENSIONS)}), 400

        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        logger.info(f"File uploaded: {filepath}")

        # Preprocess and predict
        img = preprocess_image(filepath)
        pred_label, confidence, treatment = model.predict(img)

        result = {
            'label': pred_label,
            'confidence': float(confidence),
            'treatment': treatment,
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        }

        # Log prediction
        predictions_log.append(result)
        logger.info(f"Prediction: {pred_label} (confidence: {confidence:.2f})")

        return jsonify(result), 200

    except Exception as e:
        logger.error(f"Error in predict: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model': 'loaded' if model.model else 'not_loaded'
    }), 200


@app.route('/info', methods=['GET'])
def info():
    """System info endpoint"""
    return jsonify({
        'name': 'Plant Disease Detection System',
        'version': '1.0.0',
        'classes': model.labels,
        'total_predictions': len(predictions_log),
        'model_type': 'MobileNetV2 Transfer Learning' if os.path.exists(MODEL_PATH) else 'Dummy Model',
        'input_size': MODEL_INPUT_SIZE
    }), 200


@app.route('/predictions', methods=['GET'])
def get_predictions():
    """Get prediction history"""
    limit = request.args.get('limit', 10, type=int)
    return jsonify(predictions_log[-limit:]), 200


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get prediction statistics"""
    if not predictions_log:
        return jsonify({'message': 'No predictions yet'}), 200

    label_counts = {}
    avg_confidence = {}
    
    for pred in predictions_log:
        label = pred['label']
        conf = pred['confidence']
        
        if label not in label_counts:
            label_counts[label] = 0
            avg_confidence[label] = 0
        
        label_counts[label] += 1
        avg_confidence[label] = (avg_confidence[label] * (label_counts[label] - 1) + conf) / label_counts[label]
    
    return jsonify({
        'total': len(predictions_log),
        'by_class': label_counts,
        'avg_confidence': {k: round(v, 3) for k, v in avg_confidence.items()}
    }), 200


@app.route('/uploads/<filename>')
def serve_upload(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


@app.errorhandler(413)
def request_entity_too_large(error):
    logger.warning("File too large")
    return jsonify({'error': f'File too large. Max size: {MAX_FILE_SIZE // 1024 // 1024}MB'}), 413


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}", exc_info=True)
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info(f"Starting Flask app on {HOST}:{PORT} (Debug: {DEBUG})")
    app.run(host=HOST, port=PORT, debug=DEBUG)
