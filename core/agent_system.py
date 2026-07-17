import os
import hashlib
from crewai import Agent, Task, Crew, Process, LLM
from core.blockchain import AgriBlockchain

# ── IMPORTATIONS DES AGENTS (Vérifie bien les noms des classes dans tes fichiers) ──
try:
    from agents.monitoring_agent import CropMonitoringAgent
    from agents.detection_agent import DiseaseDetectionAgent
    from agents.irrigation_agent import IrrigationAgent
    from agents.logistics_agent import LogisticsAgent
    from agents.market_agent import MarketAgent
except ImportError as e:
    print(f"⚠️ Erreur critique d'importation dans /agents : {e}")

# ── CONFIGURATION LLM ──
# Utilisation de Llama 3.1 8B pour la rapidité et la stabilité des quotas

api_key = os.getenv("GEMINI_API_KEY")
agri_llm = LLM(
    model="groq/llama-3.1-8b-instant", 
    temperature=0.1,
    api_key=os.environ.get("GROQ_API_KEY")
)

# ── INSTANCIATION DES AGENTS (AGENTIC AI LAYER) ──
monitor_ai = Agent(
    role='Surveillant IoT', 
    goal='Analyser les paramètres du sol et de l air', 
    backstory='Expert en monitoring agricole à Larache.', 
    llm=agri_llm,
    verbose=True
)
detection_ai = Agent(
    role='Pathologiste Vision', 
    goal='Valider les diagnostics de maladies du drone', 
    backstory='Spécialiste en vision par ordinateur et santé végétale.', 
    llm=agri_llm,
    verbose=True
)
irrigation_ai = Agent(
    role='Gestionnaire Eau', 
    goal='Optimiser la dose d irrigation exacte', 
    backstory='Agronome digital expert en économie d eau.', 
    llm=agri_llm,
    verbose=True
)
logistics_ai = Agent(
    role='Contrôleur Supply Chain', 
    goal='Vérifier la conformité de la chaîne du froid', 
    backstory='Garant de la qualité des produits pour l export.', 
    llm=agri_llm,
    verbose=True
)
market_ai = Agent(
    role='Analyste Marché', 
    goal='Certifier le lot et générer la preuve blockchain', 
    backstory='Expert en certification BIBDA et traçabilité.', 
    llm=agri_llm,
    verbose=True
)

# ── AGENTIC INTELLIGENCE BRIDGE ──
class AgriAgentChain:
    def __init__(self):
        # AI Integration Module (Modèles entraînés)
        self.det_tool = DiseaseDetectionAgent()
        self.irr_tool = IrrigationAgent()
        # Blockchain Connector
        self.blockchain = AgriBlockchain()

    def run_full_cycle(self, image_path, sensor_data, transport_temp):
        """
        Exécute l'architecture complète : Perception -> Raisonnement -> Blockchain
        """
        try:
            # 1. ÉTAPE DE PERCEPTION (Appel des modèles ML/CNN locaux)
            det_res = self.det_tool.detect(image_path)
            irr_res = self.irr_tool.decide(
                det_res['label'], 
                sensor_data['humidity'], 
                sensor_data['temp']
            )

            # 2. ÉTAPE DE RAISONNEMENT (Multi-Agent System)
            # Les instructions sont courtes pour éviter le RateLimit de l'API Groq
            tasks = [
                Task(
                    description=f"Analyser ces données IoT : {sensor_data}", 
                    agent=monitor_ai, 
                    expected_output="Rapport sol bref (1 phrase)."
                ),
                Task(
                    description=f"Le modèle CNN a détecté : {det_res}. Confirmer.", 
                    agent=detection_ai, 
                    expected_output="Verdict santé court."
                ),
                Task(
                    description=f"Le modèle ML suggère : {irr_res}. Valider l action.", 
                    agent=irrigation_ai, 
                    expected_output="Volume eau final."
                ),
                Task(
                    description=f"Température camion : {transport_temp}°C. Vérifier conformité.", 
                    agent=logistics_ai, 
                    expected_output="Statut logistique bref."
                ),
                Task(
                    description="Générer le certificat final pour ancrage blockchain.", 
                    agent=market_ai, 
                    expected_output="Signature certifiée BIBDA."
                )
            ]

            # Configuration de la Crew (Orchestration)
            agri_crew = Crew(
                agents=[monitor_ai, detection_ai, irrigation_ai, logistics_ai, market_ai],
                tasks=tasks,
                process=Process.sequential,
                max_rpm=2 # Sécurité critique pour éviter d'être banni par Groq pendant la démo
            )

            # Lancement du processus
            result = str(agri_crew.kickoff())

            # 3. ÉTAPE D'ANCRAGE (Blockchain Layer)
            # On enregistre le rapport final et les données IoT saisies
            tx_hash = self.blockchain.add_block(result, sensor_data)

            return {
                "status": "SUCCESS", 
                "report": result, 
                "hash": tx_hash
            }

        except Exception as e:
            print(f"❌ Erreur lors du cycle agentique : {str(e)}")
            return {
                "status": "ERROR",
                "report": f"Une erreur technique est survenue : {str(e)}",
                "hash": "0xFAILED"
            }