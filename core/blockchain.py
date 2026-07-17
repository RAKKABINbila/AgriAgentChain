import hashlib
import json
import os
from datetime import datetime

class AgriBlockchain:
    def __init__(self):
        # Chemin vers le registre (simulant un serveur décentralisé)
        self.file_path = os.path.join(os.path.dirname(__file__), 'data', 'blockchain_ledger.json')
        self.ensure_storage()

    def ensure_storage(self):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def add_block(self, report, sensors):
        """Simule l'exécution d'un Smart Contract Ethereum/Hyperledger"""
        with open(self.file_path, 'r') as f:
            chain = json.load(f)

        # Logique de chaînage (Lien avec le bloc précédent)
        prev_hash = chain[-1]['hash'] if chain else "0" * 64
        timestamp = datetime.now().isoformat()
        
        # Données à ancrer (Payload)
        block_content = {
            "prev_hash": prev_hash,
            "sensors": sensors,
            "report": report,
            "timestamp": timestamp
        }
        
        # Génération du Hash type Ethereum (Transaction ID)
        tx_hash = "0x" + hashlib.sha256(json.dumps(block_content).encode()).hexdigest()
        
        new_block = {
            "index": len(chain) + 1,
            "timestamp": timestamp,
            "tx_id": tx_hash,
            "previous_hash": prev_hash,
            "hash": tx_hash,
            "status": "FINALIZED_ON_CHAIN"
        }

        chain.append(new_block)
        with open(self.file_path, 'w') as f:
            json.dump(chain, f, indent=4)
        
        return tx_hash