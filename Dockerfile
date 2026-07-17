FROM python:3.11-slim

# Installation des dépendances système pour OpenCV/Vision
# Installation des dépendances système pour OpenCV/Vision
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app

# Copie d'abord le requirements pour optimiser le cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie tout ton code (core, agents, models, etc.)
COPY . .

EXPOSE 5000

# Lance l'app via le module core
CMD ["python", "-m", "core.app"]