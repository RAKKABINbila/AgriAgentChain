import hashlib
from agents.irrigation_agent import IrrigationAgent
from core.blockchain import BlockchainProvider

class AgenticBridge:
    def __init__(self):
        # Utilisation de la logique LangChain : Un agent pour une tâche
        self.irrigation_agent = IrrigationAgent()
        self.blockchain = BlockchainProvider()

    def orchestrate_event(self, topic, data):
        """Simule le comportement de Kafka (Topic-based Orchestration)"""
        print(f"[KAFKA BUS] Nouveau message sur le topic: {topic}")
        
        decision = None
        if topic == "humidity":
            decision = self.irrigation_agent.run_logic(data)
        
        if decision:
            # Ancrage Blockchain (Preuve de confiance)
            self.blockchain.add_to_ledger(topic, decision)
            return decision
        return "No action required"