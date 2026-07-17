import pandas as pd
import numpy as np
import os

def generate_irrigation_dataset(n_samples=2000):
    # Features : Humidité (20-80%), Température (15-40°C), Santé (0: Malade, 1: Sain)
    data = {
        'humidity': np.random.uniform(20, 80, n_samples),
        'temperature': np.random.uniform(15, 40, n_samples),
        'health_status': np.random.randint(0, 2, n_samples) 
    }
    df = pd.DataFrame(data)

    # Logique cible pour l'IA : Dose optimale (L/m²)
    # On vise -30% d'eau en étant précis [cite: 115]
    df['optimal_dose'] = (65 - df['humidity']).clip(lower=0) * 0.12
    df.loc[df['health_status'] == 0, 'optimal_dose'] *= 1.35 # +35% si malade
    df.loc[df['temperature'] > 30, 'optimal_dose'] *= 1.15 # +15% si forte chaleur

    os.makedirs('data', exist_ok=True)
    df.to_csv('data/irrigation_data.csv', index=False)
    print("✅ Dataset 'data/irrigation_data.csv' créé !")

generate_irrigation_dataset()