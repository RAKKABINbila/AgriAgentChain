import pandas as pd
import os
from sklearn.ensemble import RandomForestRegressor
import joblib

# Utilise un chemin absolu basé sur l'emplacement du script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "irrigation_data.csv")

# 1. Charger les données
if not os.path.exists(DATA_PATH):
    # Si le fichier est juste dans un dossier 'data' local au script
    DATA_PATH = os.path.join(BASE_DIR, "data", "irrigation_data.csv")

df = pd.read_csv(DATA_PATH)
print(f"✅ Données chargées depuis : {DATA_PATH}")

# 2. Entraînement
X = df[['humidity', 'temperature', 'health_status']]
y = df['optimal_dose']

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# 3. Sauvegarder dans models (à la racine du projet)
MODEL_SAVE_PATH = os.path.join(BASE_DIR, "..", "models", "irrigation_model.joblib")
os.makedirs(os.path.dirname(MODEL_SAVE_PATH), exist_ok=True)

joblib.dump(model, MODEL_SAVE_PATH)
print(f"✅ Modèle sauvegardé dans : {MODEL_SAVE_PATH}")