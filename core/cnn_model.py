import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, random_split
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, precision_score, recall_score, f1_score
import os

# ===============================
# 1. MODÈLE
# ===============================
class StrawberryCNN(nn.Module):
    def __init__(self, num_classes):
        super().__init__()

        self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)

        self.flatten_size = self._get_conv_output()

        self.fc1 = nn.Linear(self.flatten_size, 512)
        self.fc2 = nn.Linear(512, num_classes)
        self.dropout = nn.Dropout(0.5)

    def _get_conv_output(self):
        x = torch.zeros(1, 3, 224, 224)
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        return x.numel()

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        return self.fc2(x)

# ===============================
# 2. DATA
# ===============================
train_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],
                         [0.229,0.224,0.225])
])

val_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],
                         [0.229,0.224,0.225])
])

data_path = '../data/raw/Strawberry_Only'

dataset = datasets.ImageFolder(data_path, transform=train_transform)

train_size = int(0.8 * len(dataset))
val_size = len(dataset) - train_size

train_dataset, val_dataset = random_split(dataset, [train_size, val_size])
val_dataset.dataset.transform = val_transform

train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=32)

print("Classes :", dataset.classes)

# ===============================
# 3. INITIALISATION
# ===============================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = StrawberryCNN(num_classes=2).to(device)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.0005)

# ===============================
# 4. TRAINING
# ===============================
best_acc = 0
train_losses = []
val_accuracies = []

print("\n🚀 Début entraînement...")

for epoch in range(10):
    model.train()
    total_loss = 0

    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    train_loss_avg = total_loss / len(train_loader)
    train_losses.append(train_loss_avg)

    # Validation
    model.eval()
    correct, total = 0, 0

    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)

            total += labels.size(0)
            correct += (preds == labels).sum().item()

    acc = 100 * correct / total
    val_accuracies.append(acc)

    print(f"Epoch {epoch+1} | Loss: {train_loss_avg:.4f} | Acc: {acc:.2f}%")

    if acc > best_acc:
        best_acc = acc
        os.makedirs('../models', exist_ok=True)
        torch.save(model.state_dict(), '../models/agri_cnn_model.pth')

print("\n✅ Modèle sauvegardé")

# ===============================
# 5. COURBES
# ===============================
plt.figure()
plt.plot(train_losses)
plt.title("Loss d'entraînement")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.savefig("../models/loss_curve.png")
plt.show()

plt.figure()
plt.plot(val_accuracies)
plt.title("Accuracy validation")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.savefig("../models/accuracy_curve.png")
plt.show()

# ===============================
# 6. ÉVALUATION
# ===============================
print("\n📊 Évaluation finale...")

model.load_state_dict(torch.load('../models/agri_cnn_model.pth', map_location=device))
model.eval()

all_preds = []
all_labels = []

with torch.no_grad():
    for images, labels in val_loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        _, preds = torch.max(outputs, 1)

        all_preds.extend(preds.cpu().numpy())
        all_labels.extend(labels.cpu().numpy())

# ===============================
# 7. MATRICE DE CONFUSION
# ===============================
cm = confusion_matrix(all_labels, all_preds)

plt.figure(figsize=(8,6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=dataset.classes,
            yticklabels=dataset.classes)

plt.xlabel("Prédictions")
plt.ylabel("Réalité")
plt.title("Matrice de confusion")

plt.savefig("../models/confusion_matrix.png")
plt.show()

# ===============================
# 8. MÉTRIQUES
# ===============================
acc = accuracy_score(all_labels, all_preds)
prec = precision_score(all_labels, all_preds)
rec = recall_score(all_labels, all_preds)
f1 = f1_score(all_labels, all_preds)

print("\n--- MÉTRIQUES ---")
print(f"Accuracy  : {acc:.4f}")
print(f"Precision : {prec:.4f}")
print(f"Recall    : {rec:.4f}")
print(f"F1-score  : {f1:.4f}")

# ===============================
# 9. RAPPORT
# ===============================
report = classification_report(all_labels, all_preds,
                               target_names=dataset.classes)

print("\n--- RAPPORT ---")
print(report)

with open("../models/report.txt", "w") as f:
    f.write(report)

print("\n✅ Tout est sauvegardé dans /models/")