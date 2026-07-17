import joblib
import os

class IrrigationAgent:
    def __init__(self, model_path='models/irrigation_model.joblib'):
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        else:
            self.model = None

    def decide(self, health_status, humidity, temperature):
        # 1. Préparation des données (Encodage)
        health_encoded = 0 if health_status == "Malade" else 1
        
        # 2. Prédiction intelligente via ML
        if self.model:
            input_data = [[humidity, temperature, health_encoded]]
            prediction = self.model.predict(input_data)[0]
        else:
            prediction = 0.0

        # 3. Résultat pour le Bridge et la Blockchain [cite: 68, 70]
        return {
            "volume": round(float(prediction), 2),
            "unit": "Litres",
            "action": "IRRIGATE" if prediction > 0.1 else "STANDBY",
            "reason": f"Basé sur ML (Santé: {health_status}, Hum: {humidity}%)"
        }