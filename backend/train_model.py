import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.metrics import classification_report
from sklearn.preprocessing import StandardScaler
import joblib

# Load dataset
csv_path = '../data/dataset_phishing.csv'
df = pd.read_csv(csv_path)

# Map label to binary
label_map = {'phishing': 1, 'legitimate': 0}
df['label'] = df['status'].map(label_map)

# Select only the most relevant features that don't leak information
selected_features = [
    'length_url', 'length_hostname', 'ip', 'nb_dots', 'nb_hyphens', 
    'nb_at', 'nb_qm', 'nb_and', 'nb_or', 'nb_eq', 'nb_underscore',
    'nb_tilde', 'nb_percent', 'nb_slash', 'nb_star', 'nb_colon',
    'nb_comma', 'nb_semicolumn', 'nb_dollar', 'nb_space',
    'ratio_digits_url', 'ratio_digits_host'
]

# Keep only features that exist in the dataset
X = df[selected_features].copy()
y = df['label']

# Scale features
scaler = StandardScaler()
X = scaler.fit_transform(X)

# Perform cross-validation
cv_scores = cross_val_score(
    RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
    X, y, cv=5
)
print("\nCross-validation scores:", cv_scores)
print("Average CV score:", cv_scores.mean())

# Final train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, shuffle=True
)

# Train final model with reduced complexity
clf = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,  # Limit tree depth to prevent overfitting
    min_samples_split=5,  # Require more samples to split
    min_samples_leaf=2,   # Require more samples in leaves
    random_state=42
)
clf.fit(X_train, y_train)

# Evaluate
y_pred = clf.predict(X_test)
print("\nTest Set Performance:")
print(classification_report(y_test, y_pred))

# Save model and scaler
joblib.dump(clf, 'model.pkl')
joblib.dump(scaler, 'scaler.pkl')

# Print feature importances
importances = pd.DataFrame({
    'feature': selected_features,
    'importance': clf.feature_importances_
})
print("\nTop 10 most important features:")
print(importances.sort_values('importance', ascending=False).head(10)) 