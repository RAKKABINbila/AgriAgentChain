from fastapi import FastAPI
import uvicorn
from core.bridge import AgenticBridge
import random

app = FastAPI(title="AgriAgentChain - Larache Smart Farm")
bridge = AgenticBridge()

@app.get("/")
def home():
    return {"message": "Système AgriAgentChain Opérationnel", "Region": "Larache"}

@app.get("/run-cycle")
def run_complete_cycle():
    """Lance un cycle complet de la ferme à l'exportation"""
    
    # 1. IoT Data (Humidité)
    hum = random.uniform(40, 80)
    res_irrigation = bridge.orchestrate_event("humidity", hum)
    
    # 2. Vision Data (Drone ML)
    res_vision = bridge.orchestrate_event("image_path", "data/raw/Strawberry_Only")
    
    # 3. Logistics Data (Cold Chain)
    temp = random.uniform(2, 7)
    res_logistics = bridge.orchestrate_event("logistics", temp)
    
    return {
        "cycle_status": "COMPLETED",
        "irrigation": res_irrigation,
        "vision": res_vision,
        "logistics": res_logistics,
        "blockchain_sync": "SUCCESS"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)