# AgriAgentChain 🌱🔗

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21415302.svg)](https://doi.org/10.5281/zenodo.21415302)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

AgriAgentChain is an open-source middleware designed for smart, autonomous, and verifiable agriculture. Built around an **Agentic Intelligence Bridge**, it transparently orchestrates Internet of Things (IoT) data streams, edge computer vision pipelines, and multi-agent systems (MAS) via CrewAI to anchor autonomous operational decisions as immutable cryptographic proofs on a tamper-evident NoSQL ledger (MongoDB).

This software was evaluated through a reproducible synthetic case study inspired by the Larache–Casablanca strawberry export corridor in Morocco.

## 🌟 Key Features
*   **Multimodal Inference:** Combines PyTorch CNNs for visual disease diagnosis (e.g., Leaf Scorch) and Scikit-Learn Random Forest models for tabular IoT telemetry (soil moisture, temperature).
*   **Agentic AI Orchestration:** Utilizes **CrewAI** to manage sequential reasoning among specialized agents (Vision Pathologist, Water Manager) for collaborative Explainable AI (XAI) outputs.
*   **Cryptographic Ledger:** Implements a strict append-only NoSQL architecture using MongoDB. Every decision and logistics alert is hashed (SHA-256) to ensure tamper-evident traceability.
*   **Automated Customs API:** Provides lightweight REST API endpoints for instant border compliance auditing.

---

## 📂 Repository Structure

The repository is structured following SoftwareX guidelines to ensure full reproducibility:

```text
AgriAgentChain/
├── .github/workflows/       # CI/CD pipelines for automated testing
├── docs/                    # Detailed architecture and API documentation
├── examples/                # Example API requests and payload structures
├── models/                  # Pre-trained ML weights (e.g., PyTorch .pth, RF .pkl)
├── sample_data/             # Synthetic IoT telemetry and drone images for testing
├── scripts/                 # Bash scripts for automated experiment reproduction
├── src/                     # Core application source code (Flask, CrewAI logic)
├── tests/                   # Unit and integration tests
├── .env.example             # Environment variables template
├── CHANGELOG.md             # Version history
├── CITATION.cff             # Academic citation metadata
├── docker-compose.yml       # Docker environment setup
├── requirements.txt         # Pinned Python dependencies
└── README.md                # This file
