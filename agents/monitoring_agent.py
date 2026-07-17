# Fichier : agents/monitoring_agent.py

class CropMonitoringAgent:
    """Surveille l'état global de la parcelle (humidité, température)"""
    def collect_data(self, sensors):
        # Récupère les données brutes des capteurs IoT
        return {"humidity": sensors['humidity'], "temp": sensors['temp']}