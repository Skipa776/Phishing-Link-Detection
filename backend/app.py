from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
# Enable CORS for all routes and all origins with all methods
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Load trained model and scaler
try:
    model = joblib.load('model.pkl')
    scaler = joblib.load('scaler.pkl')
    logger.info("Successfully loaded model and scaler")
except Exception as e:
    logger.error(f"Error loading model: {e}")
    model = None
    scaler = None

def extract_features(url):
    """Extract the same features used in training"""
    features = {
        'length_url': len(url),
        'length_hostname': len(url.split('/')[2]) if len(url.split('/')) > 2 else 0,
        'ip': 1 if any(c.isdigit() for c in url.split('/')[2]) else 0,
        'nb_dots': url.count('.'),
        'nb_hyphens': url.count('-'),
        'nb_at': url.count('@'),
        'nb_qm': url.count('?'),
        'nb_and': url.count('&'),
        'nb_or': url.count('|'),
        'nb_eq': url.count('='),
        'nb_underscore': url.count('_'),
        'nb_tilde': url.count('~'),
        'nb_percent': url.count('%'),
        'nb_slash': url.count('/'),
        'nb_star': url.count('*'),
        'nb_colon': url.count(':'),
        'nb_comma': url.count(','),
        'nb_semicolumn': url.count(';'),
        'nb_dollar': url.count('$'),
        'nb_space': url.count(' '),
        'ratio_digits_url': sum(c.isdigit() for c in url) / len(url),
        'ratio_digits_host': sum(c.isdigit() for c in url.split('/')[2]) / len(url.split('/')[2]) if len(url.split('/')) > 2 else 0
    }
    
    # Convert to array in the same order as training
    feature_names = [
        'length_url', 'length_hostname', 'ip', 'nb_dots', 'nb_hyphens',
        'nb_at', 'nb_qm', 'nb_and', 'nb_or', 'nb_eq', 'nb_underscore',
        'nb_tilde', 'nb_percent', 'nb_slash', 'nb_star', 'nb_colon',
        'nb_comma', 'nb_semicolumn', 'nb_dollar', 'nb_space',
        'ratio_digits_url', 'ratio_digits_host'
    ]
    return np.array([features[f] for f in feature_names]).reshape(1, -1)

@app.route('/predict', methods=['POST', 'OPTIONS'])
def predict():
    logger.debug(f"Received {request.method} request")
    logger.debug(f"Request headers: {request.headers}")
    
    if request.method == 'OPTIONS':
        logger.debug("Handling OPTIONS request")
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response

    try:
        logger.debug(f"Request data: {request.get_data()}")
        data = request.get_json()
        if not data or 'links' not in data:
            logger.warning("No links provided in request")
            return jsonify({'error': 'No links provided'}), 400
        
        links = data.get('links', [])
        if not links:
            logger.debug("Empty links array received")
            return jsonify([])
        
        logger.info(f"Processing {len(links)} links")
        results = []
        for url in links:
            try:
                # Extract features and scale them
                X = extract_features(url)
                X_scaled = scaler.transform(X)
                
                # Make prediction
                pred = model.predict(X_scaled)[0]
                
                result = {
                    'url': url,
                    'phishing': bool(pred)
                }
                results.append(result)
                logger.debug(f"Processed URL {url}: {result}")
            except Exception as e:
                logger.error(f"Error processing URL {url}: {str(e)}")
                results.append({
                    'url': url,
                    'error': str(e),
                    'phishing': False  # Default to safe if we can't analyze
                })
        
        logger.info("Successfully processed all links")
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error in predict endpoint: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logger.info("Starting Flask server...")
    # Run on all interfaces
    app.run(host='0.0.0.0', port=5000, debug=True) 