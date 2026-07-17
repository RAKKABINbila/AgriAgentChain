import time
import random
import datetime
import hashlib
from pymongo import MongoClient

def run_logistics_simulator():
    print("🚀 [LOGISTICS_AGENT] Simulateur de transport démarré...")
    print("📍 Trajet : Coopérative Larache ➔ Port de Casablanca")
    
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger
    except Exception as e:
        print(f"❌ Erreur connexion MongoDB : {e}")
        return

    step = 0
    while True:
        step += 1
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Simulation d'une hausse critique de température au bout de la 3ème mesure (panne de froid)
        if step == 3:
            truck_temp = 11.8  # Anomalie !
            decision = "ALERT_COLD_CHAIN_BREACH"
            report = f"🚨 RUPTURE DE LA CHAÎNE DU FROID détectée par le simulateur au KM 120. Température actuelle : {truck_temp}°C. Risque élevé pour les fraises."
        else:
            truck_temp = random.uniform(4.0, 6.5)  # Température normale conforme
            decision = "STATUS_LOGISTICS_OPTIMAL"
            report = f"✨ Transport en cours. Température du conteneur stable à {truck_temp:.1f}°C. Flux logistique conforme."

        # Génération du Hash SHA-256 pour simuler l'ancrage Blockchain
        payload = f"{timestamp}{decision}{truck_temp}"
        tx_hash = hashlib.sha256(payload.encode()).hexdigest()

        # Construction du bloc NoSQL
        logistics_block = {
            "timestamp": timestamp,
            "source": "LOGISTICS_AGENT",
            "decision": decision,
            "rapport": report,
            "hash": tx_hash
        }

        # Insertion automatique dans le Ledger
        db_collection.insert_one(logistics_block)
        print(f"📦 [Bloc #{step}] Enregistré dans le Ledger NoSQL | Temp: {truck_temp:.1f}°C | Action: {decision}")
        
        # Attendre 5 secondes avant la prochaine mesure (pour la démo)
        time.sleep(5)

if __name__ == '__main__':
    run_logistics_simulator()