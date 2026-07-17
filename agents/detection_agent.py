import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
import os

# ==========================================================
# 1. ARCHITECTURE DU CERVEAU (Indispensable pour charger le .pth)
# ==========================================================
class StrawberryCNN(nn.Module):
    def __init__(self, num_classes=2):
        super(StrawberryCNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)

        # La taille 64*56*56 correspond à une image d'entrée 224x224
        self.fc1 = nn.Linear(64 * 56 * 56, 512)
        self.fc2 = nn.Linear(512, num_classes)
        self.dropout = nn.Dropout(0.5)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        return self.fc2(x)

# ==========================================================
# 2. L'AGENT DE DÉTECTION (L'interface qui utilise le modèle)
# ==========================================================
class DiseaseDetectionAgent:
    def __init__(self, model_path='models/agri_cnn_model.pth'):
        # Détection du matériel (GPU ou CPU)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # On crée le corps de l'IA
        self.model = StrawberryCNN(num_classes=2).to(self.device)
        
        # On charge la mémoire (le modèle déjà entraîné)
        if os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            print(f"✅ Intelligence Vision chargée avec succès depuis {model_path}")
        else:
            print(f"⚠️ ATTENTION : Le fichier {model_path} est introuvable !")

        self.model.eval() # Mode évaluation pour la prédiction

        # Préparation de l'image (doit être identique à l'entraînement)
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

    def detect(self, image_path):
        """Prend une image et communique le diagnostic à l'Agent d'Irrigation"""
        try:
            img = Image.open(image_path).convert('RGB')
            img_t = self.transform(img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                output = self.model(img_t)
                prob, pred = torch.max(torch.softmax(output, dim=1), 1)
            
            # Mapping des classes
            classes = ["Malade", "Sain"]
            label = classes[pred.item()]
            
            return {
                "status": "SUCCESS",
                "label": label,
                "confidence": round(float(prob.item()), 4)
            }
        except Exception as e:
            return {"status": "ERROR", "message": str(e)}