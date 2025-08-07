Phishing Proof of Concept
A project to detect phishing links using a machine learning backend and a Chrome extension frontend.
<pre>
phish_proof_of_concept/
│
├── backend/
│   ├── app.py
│   ├── train_model.py
│   ├── requirements.txt
│   ├── model.pkl
│   └── scaler.pkl
│
├── chrome_extension/
│   ├── background.js
│   ├── content.js
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.js
│   └── images/
│       ├── icon.svg
│       └── icon16.png
│
├── data/
│   ├── dataset_phishing.csv
│   └── PhiUSIIL_Phishing_URL_Dataset.csv
│
├── testing/
│   ├── test_backend.py
│   └── test_links.html
│
└── README.md
</pre>

Folder and File Descriptions:

backend/
app.py: Flask API that exposes a /predict endpoint for phishing link detection. Loads a trained model and scaler, extracts features from URLs, and returns predictions.
train_model.py: Script to train a Random Forest model on phishing datasets. Handles feature extraction, scaling, cross-validation, and model persistence.
requirements.txt: Python dependencies for the backend (Flask, Flask-CORS, scikit-learn, pandas, joblib).
model.pkl: Serialized trained machine learning model (Random Forest).
scaler.pkl: Serialized feature scaler used during model training.

chrome_extension/
background.js: Handles extension events, message passing, and content script injection.
content.js: Scans all links on a page, sends them to the backend for analysis, and highlights phishing links in the DOM.
manifest.json: Chrome extension manifest (v3), defines permissions, scripts, and extension metadata.
popup.html: UI for the extension popup, displays scan results and warnings.
popup.js: Handles popup logic, displays results, and communicates with the background script.
images/: Contains extension icons.
icon.svg: Main SVG icon for the extension.
icon16.png: 16x16 PNG icon for the extension.

data/
dataset_phishing.csv: Main dataset used for training the phishing detection model.
PhiUSIIL_Phishing_URL_Dataset.csv: Additional phishing URL dataset.

testing/
test_backend.py: Python script to test the backend API by sending sample links and printing the response.
test_links.html: HTML page with legitimate and suspicious links for manual testing of the Chrome extension.

Usage:

Backend -
1. Install dependencies with: pip install -r backend/requirements.txt

2. Train the model (optional, if you want to retrain): python backend//train_model.py

3. Start the Flask server: python backend/app.py

Chrome Extension -
1. Load the chrome_extension/ folder as an unpacked extension in Chrome.
2. Click the extension icon to scan the current page for phishing links.
3. The popup will display results and highlight suspicious links directly on the page.

Testing -
Use testing/test_backend.py to verify backend predictions.
Open testing/test_links.html in your browser and use the extension to see detection in action.

Notes
The backend must be running locally on port 5000 for the extension to work.
The model and scaler files are required for predictions; retrain if missing.
Datasets are provided for experimentation and retraining.
