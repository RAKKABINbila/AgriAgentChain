import os
import json
import datetime
import hashlib
import re  # Inclus pour le nettoyage intelligent par expressions régulières
import markdown  # Inclus pour convertir le texte brut de CrewAI en HTML propre
from flask import Flask, render_template, request, jsonify, render_template_string, make_response
from pymongo import MongoClient 
from core.agent_system import AgriAgentChain
from weasyprint import HTML  # Requis pour compiler le HTML premium en PDF à la volée

# Configuration Flask
app = Flask(__name__)

# Gestion des dossiers (Uploads)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialisation du Bridge Agentique
bridge = AgriAgentChain()

# Format retenu pour TOUT le projet : style "Ethereum" -> préfixe 0x + 64 caractères
# hexadécimaux (SHA-256). Exemple valide : 0x1a1d08eb...d4b5e6c39 (66 caractères au total).
# C'est exactement le format que produit AgriBlockchain.add_block() dans core/blockchain.py.
HASH_PATTERN = re.compile(r"^0x[0-9a-fA-F]{64}$")


def is_valid_tx_hash(value):
    """
    Vérifie qu'une valeur est bien un hash au format retenu par le projet :
    préfixe '0x' + 64 caractères hexadécimaux (66 caractères au total).
    Rejette les valeurs vides/corrompues ou les hash bruts sans préfixe.
    """
    return isinstance(value, str) and bool(HASH_PATTERN.match(value))


def make_fallback_hash(*parts):
    """
    Génère un hash de secours dans le MÊME format que celui utilisé partout
    ailleurs dans le projet (préfixe 0x + 64 hex), pour qu'il reste valide
    face à is_valid_tx_hash() et utilisable dans toutes les routes.
    """
    raw = hashlib.sha256("".join(str(p) for p in parts).encode()).hexdigest()
    return f"0x{raw}"


def lot_id_from_hash(tx_hash):
    """
    Construit un identifiant de lot lisible à partir du hash, en ignorant
    le préfixe '0x' pour ne garder que des caractères hexadécimaux utiles.
    """
    digits = tx_hash[2:] if tx_hash.startswith("0x") else tx_hash
    return f"LOT-{digits[:8].upper()}"


def clean_and_populate_report(report_text, tx_hash, current_time):
    """
    Nettoie et remplace dynamiquement toutes les variantes de balises textuelles 
    générées par l'agent CrewAI (Identifiant, Date, Émetteur et Hash du Certificat).
    """
    if not report_text:
        return ""
        
    date_prod = current_time.split()[0]
    heure_prod = current_time.split()[1] if len(current_time.split()) > 1 else ""
    lot_id = lot_id_from_hash(tx_hash)
    
    # 1. Remplissage des blocs d'identifiants et dates (gestion des variantes)
    # Toutes les variantes de crochets [Date actuelle], [Heure actuelle],
    # [Numéro de lot attribué], etc. générées librement par le LLM CrewAI sont
    # couvertes ici par des regex volontairement larges sur le contenu des
    # crochets (date/heure/lot), plutôt que sur une formulation exacte.
    report_text = re.sub(r"\[[^\]]*[Ii]dentifiant[^\]]*lot[^\]]*\]", f"**{lot_id}**", report_text)
    report_text = re.sub(r"\[[^\]]*[Nn]uméro[^\]]*lot[^\]]*\]", f"**{lot_id}**", report_text)
    report_text = re.sub(r"\[[^\]]*[Dd]ate[^\]]*\]", f"**{date_prod}**", report_text)
    report_text = re.sub(r"\[[^\]]*[Hh]eure[^\]]*\]", f"**{heure_prod}**", report_text)
    report_text = re.sub(r"\[[I|i]nsérer le type de produit\]", "**Fraise Marocaine Premium (Fragaria ananassa)**", report_text)
    report_text = re.sub(r"\[[I|i]nsérer la description du produit\]", "*Fruits frais destinés à l'exportation internationale via le Port de Casablanca.*", report_text)
    report_text = re.sub(r"\[[I|i]nsérer le nom de l'entreprise ou de l'organisme émetteur\]", "**AgriAgentChain Middleware v2.0**", report_text)
    # Variante "Validation" : tout crochet mentionnant la personne/l'organisation
    # responsable de la validation est remplacé par l'autorité émettrice du
    # middleware, plutôt que de laisser un champ vide non rempli par l'agent.
    report_text = re.sub(r"\[[^\]]*[Vv]alidation[^\]]*\]", "**AgriAgentChain Middleware v2.0 (Validation Automatisée)**", report_text)
    report_text = re.sub(r"\[[^\]]*responsable[^\]]*\]", "**AgriAgentChain Middleware v2.0 (Validation Automatisée)**", report_text)
    
    # Remplacements directs sur les structures de lignes (en-tête en début de
    # ligne suivi de ':', y compris la variante "Numéro de lot" en minuscules
    # au milieu d'une puce, déjà couverte par la regex de crochets ci-dessus).
    report_text = re.sub(r"^Identifiant du Lot\s*:\s*.*$", f"Identifiant du Lot : **{lot_id}**", report_text, flags=re.MULTILINE)
    report_text = re.sub(r"^Numéro de [Ll]ot\s*:\s*.*$", f"Numéro de Lot : **{lot_id}**", report_text, flags=re.MULTILINE)
    report_text = re.sub(r"^Date\s*:\s*.*$", f"Date : **{date_prod}**", report_text, flags=re.MULTILINE)
    report_text = re.sub(r"^Heure\s*:\s*.*$", f"Heure : **{heure_prod}**", report_text, flags=re.MULTILINE)
    report_text = re.sub(r"Date et Heure de Génération\s*:\s*.*", f"Date et Heure de Génération : **{date_prod} à {heure_prod}**", report_text)
    report_text = re.sub(r"Date et Heure de Certification\s*:\s*.*", f"Date et Heure de Certification : **{date_prod} à {heure_prod}**", report_text)
    report_text = re.sub(r"Emetteur du Certificat\s*:\s*.*", "Emetteur du Certificat : **AgriAgentChain Middleware v2.0**", report_text)

    # 2. Remplissage des lignes d'Ancrage Blockchain et Adresse/Hash de l'Ancre
    # tx_hash est déjà au format 0x + 64 hex : on l'utilise directement comme
    # adresse de l'ancre, sans fabriquer une adresse dérivée séparée (source de
    # désynchronisation entre le rapport affiché et le lien réellement valide).
    blockchain_address = tx_hash

    # IMPORTANT : on neutralise aussi toute occurrence laissée par l'agent CrewAI
    # lui-même (texte libre généré par le LLM) qui réciterait un hash différent
    # de tx_hash, AVANT les remplacements de crochets ci-dessous. Sans ça, le
    # rapport peut afficher un hash périmé même si le bouton de téléchargement,
    # lui, est correct.
    stray_hash_pattern = re.compile(r"0x[0-9a-fA-F]{64}")
    report_text = stray_hash_pattern.sub(tx_hash, report_text)

    # Remplacements des crochets résiduels (y compris l'explication de l'algorithme)
    report_text = re.sub(r"\[[I|i]nsérer l'adresse de l'ancre blockchain\]", f"`{blockchain_address}`", report_text)
    report_text = re.sub(r"\[[I|i]nsérer le hash de l'ancre blockchain\]", f"`{tx_hash}`", report_text)
    report_text = re.sub(r"\[[I|i]nsérer le hash du certificat.*\]", f"`{tx_hash}`", report_text)
    report_text = re.sub(r"\[[I|i]nsérer l'ancre blockchain\]", f"✓ Ancré dans la Blockchain avec le Hash `{tx_hash}`", report_text)
    report_text = re.sub(r"\[[I|i]nsérer le hash de la transaction\]", f"`{tx_hash}`", report_text)

    # Remplacements sur les en-têtes de lignes générées par l'agent
    report_text = re.sub(r"Adresse de l'Ancre\s*:\s*.*", f"Adresse de l'Ancre : `{blockchain_address}`", report_text)
    report_text = re.sub(r"Hash de l'Ancre\s*:\s*.*", f"Hash de l'Ancre : `{tx_hash}`", report_text)
    report_text = re.sub(r"Ancre Blockchain\s*:\s*.*", f"Ancre Blockchain : ✓ Sécurisé de manière immuable dans le Ledger NoSQL avec le Hash `{tx_hash}`", report_text)
    report_text = re.sub(r"Hash du Certificat\s*:\s*.*", f"Hash du Certificat : `{tx_hash}`", report_text)

    # 3. Suppression stricte de la section Signature BIBDA
    lines = report_text.split('\n')
    cleaned_lines = []
    for line in lines:
        if "SIGNATURE" in line.upper() or "BIBDA" in line.upper():
            continue
        if "[INSÉRER LA SIGNATURE" in line.upper():
            continue
        cleaned_lines.append(line)
        
    return '\n'.join(cleaned_lines)


def build_passport_pdf(block, hash_proof):
    """
    Construit le PDF du passeport de traçabilité à partir d'un bloc du ledger.
    Factorisé pour être réutilisé par /trace (affichage) et /download_report (téléchargement).
    """
    detailed_report = block.get('rapport', block.get('report', ''))
    timestamp = block.get('timestamp', 'Date non spécifiée')

    # Nettoyage et injection dans le PDF consommateur
    detailed_report = clean_and_populate_report(detailed_report, hash_proof, timestamp)
    detailed_report = markdown.markdown(detailed_report)

    decision_upper = str(block.get('decision', '')).upper()
    report_upper = str(detailed_report).upper()

    if "MALADE" in decision_upper or "BREACH" in decision_upper or "MALADE" in report_upper:
        status_badge = "❌ NON CONFORME / ALERTE SANITAIRE OU LOGISTIQUE"
        badge_color = "#c0392b"
    else:
        status_badge = "✓ TRAÇABILITÉ CERTIFIÉE CONFORME"
        badge_color = "#2e7d32"

    html_pdf_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{ size: A4; margin: 18mm 15mm; }}
            body {{ font-family: 'Helvetica', 'Arial', sans-serif; color: #1e3020; line-height: 1.6; background-color: #ffffff; }}
            .banner {{ background-color: #1a2a1d; color: white; padding: 25px; border-bottom: 5px solid #4caf50; border-radius: 4px; }}
            .banner h1 {{ margin: 0; font-size: 19pt; letter-spacing: -0.5px; }}
            .status-container {{ margin: 20px 0; }}
            .badge {{ background-color: {{ badge_color }}; color: white; padding: 8px 15px; font-weight: bold; font-size: 10pt; border-radius: 20px; text-transform: uppercase; }}
            .section-title {{ font-size: 13pt; font-weight: bold; color: #1a2a1d; border-left: 4px solid #4caf50; padding-left: 10px; margin-top: 25px; margin-bottom: 12px; }}
            .data-table {{ width: 100%; border-collapse: collapse; margin-top: 5px; }}
            .data-table td {{ padding: 11px 14px; border: 1px solid #e2e8f0; font-size: 10.5pt; }}
            .data-table td.label {{ font-weight: bold; background-color: #f8faf9; color: #4a5568; width: 35%; }}
            .crypto-box {{ font-family: monospace; background-color: #0f172a; color: #34d399; padding: 12px; border-radius: 6px; font-size: 9.5pt; word-break: break-all; margin-top: 5px; border: 1px solid #1e293b; }}
            .ai-report {{ background-color: #f8fafc; border: 1px solid #e2e8f0; padding: 18px; border-radius: 8px; font-size: 10.5pt; margin-top: 5px; }}
            .footer {{ text-align: center; margin-top: 40px; font-size: 8.5pt; color: #718096; border-top: 1px solid #edf2f7; padding-top: 15px; }}
        </style>
    </head>
    <body>
        <div class="banner">
            <h1>AGRIAGENTCHAIN : PASSEPORT DE TRAÇABILITÉ</h1>
            <p style="margin: 5px 0 0 0; color: #a2b7a5; font-size: 10pt;">Vérification Transparente du Producteur au Consommateur Final</p>
        </div>

        <div class="status-container">
            <span class="badge">{{ status_badge }}</span>
        </div>

        <div class="section-title">1. Origine & Acheminement du Produit</div>
        <table class="data-table">
            <tr><td class="label">Fruit / Variété</td><td>Fraise Marocaine Premium (Fragaria ananassa)</td></tr>
            <tr><td class="label">Source de Culture</td><td>Coopérative Agricole de Larache, Région du Gharb, Maroc 🇲🇦</td></tr>
            <tr><td class="label">Date d'Ancrage (Blockchain)</td><td>{{ block.timestamp }}</td></tr>
            <tr><td class="label">Hub Logistique International</td><td>Axe d'Exportation : Port de Casablanca</td></tr>
        </table>

        <div class="section-title">2. Empreinte d'Intégrité Cryptographique (SHA-256)</div>
        <p style="font-size: 9.5pt; color: #4a5568; margin: 0 0 8px 0;">Ce code garantit que les données issues des capteurs IoT n'ont subi aucune modification humaine :</p>
        <div class="crypto-box">{{ hash_proof }}</div>

        <div class="section-title">3. Journal d'Audit Transparent (Décisions IA de l'Agent)</div>
        <div class="ai-report">
            <p style="margin-top: 0; font-weight: bold; color: #2d3748;">Rapport d'explicabilité généré automatiquement par l'infrastructure multi-agents :</p>
            {{ detailed_report | safe }}
        </div>

        <div class="footer">
            Passeport Numérique Émis par AgriAgentChain Middleware v2.0.<br>
            Projet de Graduation Master Business Intelligence & Big Data Analytics - Faculté des Sciences, El Jadida.
        </div>
    </body>
    </html>
    """

    rendered_html = render_template_string(
        html_pdf_template,
        block=block,
        hash_proof=hash_proof,
        detailed_report=detailed_report,
        badge_color=badge_color,
        status_badge=status_badge
    )

    return HTML(string=rendered_html).write_pdf()


@app.route('/', methods=['GET', 'POST'])
def index():
    results = None
    if request.method == 'POST':
        try:
            humidity = float(request.form.get('humidity', 0))
            temperature = float(request.form.get('temperature', 0))
            truck_temp = float(request.form.get('truck_temp', 0))
            
            file = request.files.get('file')
            if file:
                img_path = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(img_path)
                
                sensor_data = {'humidity': humidity, 'temp': temperature}
                
                # Lancement du cycle IA + Blockchain
                raw_results = bridge.run_full_cycle(img_path, sensor_data, truck_temp)
                
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # --- Sécurisation stricte de la récupération du hash ---
                # On ne fait JAMAIS confiance aveuglément à raw_results.get('hash', ...).
                # Le format retenu pour TOUT le projet est : préfixe '0x' + 64
                # caractères hexadécimaux (66 caractères au total), produit par
                # AgriBlockchain.add_block(). Si la valeur renvoyée par le bridge
                # ne respecte pas ce format (vide, corrompue, ou "0xFAILED" en cas
                # d'erreur agentique), on génère un nouveau hash de secours dans
                # CE MÊME format, pour rester cohérent avec is_valid_tx_hash.
                candidate_hash = raw_results.get('hash') if raw_results else None
                
                if is_valid_tx_hash(candidate_hash):
                    tx_hash = candidate_hash
                else:
                    tx_hash = make_fallback_hash(timestamp, truck_temp, humidity, temperature)
                    print(f"⚠️ Hash invalide ou absent reçu du bridge ('{candidate_hash}'). "
                          f"Nouveau hash généré côté serveur (format 0x+64 hex) : {tx_hash}")
                # ----------------------------------------------------------------
                
                # --- INTERCEPTION LOGISTIQUE (CHAÎNE DU FROID) ---
                if truck_temp > 8.0:
                    try:
                        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
                        db = client.agri_agent_chain
                        db_collection = db.blockchain_ledger
                        
                        msg_logistique = f"ALERTE RUPTURE CHAÎNE DU FROID : Température critique détectée dans le conteneur : {truck_temp}°C (Seuil de conformité maximum : 8.0°C). Risque d'altération de la qualité biologique de la cargaison."
                        
                        logistics_hash = make_fallback_hash(timestamp, msg_logistique)
                        
                        logistics_block = {
                            "timestamp": timestamp,
                            "source": "LOGISTICS_AGENT",
                            "decision": "ALERT_COLD_CHAIN_BREACH",
                            "rapport": msg_logistique,
                            "hash": logistics_hash
                        }
                        db_collection.insert_one(logistics_block)
                    except Exception as mongo_err:
                        print(f"Erreur d'ancrage du bloc logistique : {mongo_err}")
                # --------------------------------------------------

                if raw_results:
                    # Extraction du texte brut du rapport (CrewAI)
                    report_content = raw_results.get('report', raw_results.get('rapport', ''))
                    
                    # Application du processeur de nettoyage par Regex
                    cleaned_report = clean_and_populate_report(report_content, tx_hash, timestamp)
                    
                    # Rendu Markdown propre pour l'affichage web
                    raw_results['rapport'] = markdown.markdown(cleaned_report)
                    raw_results['report'] = cleaned_report
                    raw_results['hash'] = tx_hash

                    # --- On garantit que ce hash est bien celui en base ---
                    # Si le bridge n'a pas déjà inséré ce bloc précis lui-même (avec ce
                    # tx_hash exact), on l'upsert ici pour que /download_report et /trace
                    # trouvent toujours le bon document.
                    try:
                        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
                        db = client.agri_agent_chain
                        db_collection = db.blockchain_ledger
                        existing = db_collection.find_one({"hash": tx_hash})
                        if not existing:
                            db_collection.insert_one({
                                "timestamp": timestamp,
                                "source": raw_results.get('source', 'CREWAI_AGENTS'),
                                "decision": raw_results.get('decision', raw_results.get('etat', 'ANALYSE_TERMINEE')),
                                "rapport": cleaned_report,
                                "hash": tx_hash
                            })
                    except Exception as mongo_err:
                        print(f"Erreur de vérification/ancrage du bloc principal : {mongo_err}")
                    # ----------------------------------------------------------------
                
                results = raw_results
                
        except Exception as e:
            print(f"Erreur formulaire: {e}")
            
    return render_template('index.html', results=results)

@app.route('/explorer')
def explorer():
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger
        ledger = list(db_collection.find({}, {'_id': 0}))
        if not ledger:
            return jsonify({"status": "Connected", "message": "Collection vide."})
        return jsonify(ledger)
    except Exception as e:
        return jsonify({"status": "Offline", "error": str(e)})

@app.route('/alerts')
def alerts():
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger
        
        raw_ledger = list(db_collection.find({}, {'_id': 0}).sort("timestamp", -1))
        
        farmer_alerts = []
        for record in raw_ledger:
            decision = record.get('decision', '')
            source = record.get('source', '')
            detailed_report = record.get('rapport', record.get('report', ''))
            tx_hash = record.get('hash', 'Non signed')
            timestamp = record.get('timestamp', 'Date non spécifiée')
            
            # Nettoyer et remplir les informations historiques pour l'affichage des alertes
            detailed_report = clean_and_populate_report(detailed_report, tx_hash, timestamp)
            
            if not detailed_report or len(detailed_report) < 20:
                detailed_report = f"Action système détectée : <strong>{decision}</strong>"
            else:
                detailed_report = markdown.markdown(detailed_report)
            
            # --- FILTRAGE UNIVERSEL TEXTUEL SÉCURISÉ ---
            decision_upper = str(decision).upper()
            source_upper = str(source).upper()
            report_upper = str(detailed_report).upper()

            is_anomaly = (
                "LOGISTICS_AGENT" in source_upper or
                "CREWAI_AGENTS" in source_upper or
                "BREACH" in decision_upper or
                "ALERT" in decision_upper or
                "MALADE" in decision_upper or 
                "LEAF_SCORCH" in decision_upper or
                "IRRIGATION" in decision_upper or
                "MALADE" in report_upper or       
                "NON CONFORME" in report_upper or  
                "VOLUME" in report_upper or        
                "DOSE" in report_upper or
                "SAIN" in report_upper or
                "CONFORME" in report_upper
            )
            
            if is_anomaly:
                if "MALADE" in decision_upper or "BREACH" in decision_upper or "LEAF_SCORCH" in decision_upper or "MALADE" in report_upper:
                    level = "CRITIQUE"
                    color = "#c0392b"
                else:
                    level = "OPTIMAL"
                    color = "#2e7d32"
                
                farmer_alerts.append({
                    "timestamp": timestamp,
                    "source": source if source else "SYSTÈME AGENTIQUE",
                    "report": detailed_report,
                    "hash": tx_hash,
                    "level": level,
                    "color": color,
                    "image": "image_field_preview.jpg"
                })
                
        return render_template('alerts.html', alerts=farmer_alerts)
    except Exception as e:
        return jsonify({"status": "Offline", "error": str(e)})


@app.route('/verify')
def verify_page():
    """
    Page de vérification publique consommateur : champ de saisie manuelle du
    hash, appelle /api/verify_export/<hash> en AJAX, et propose un lien vers
    /trace/<hash> pour consulter le passeport PDF complet.
    """
    return render_template('verify.html')


@app.route('/api/verify_export/<hash_proof>', methods=['GET'])
def verify_export(hash_proof):
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger
        block = db_collection.find_one({"hash": hash_proof}, {'_id': 0})
        
        if not block:
            return jsonify({"status": "REJECTED", "message": "Preuve introuvable."}), 404
            
        decision = str(block.get('decision', '')).upper()
        if "MALADE" in decision or "BREACH" in decision or "LEAF_SCORCH" in decision:
            return jsonify({"status": "EXPORT_DENIED", "reason": "Rupture de conformité."}), 400
            
        return jsonify({
            "status": "APPROVED",
            "certification": "DIGITAL_EXPORT_CERTIFICATE_VALID",
            "origin": "Région Larache / Gharb (Maroc)",
            "gateway_export": "Port de Casablanca - Point de Contrôle Automatisé",
            "timestamp_verification": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "proof_of_trust": hash_proof
        }), 200
    except Exception as e:
        return jsonify({"status": "ERROR", "message": str(e)}), 500


# =====================================================================
# INTERFACE CONSOMMATEUR (PASSEPORT PDF VIA WEASYPRINT)
# =====================================================================

@app.route('/trace/<hash_proof>')
def trace_consumer(hash_proof):
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger
        
        block = db_collection.find_one({"hash": hash_proof}, {'_id': 0})
        
        if not block:
            return f"<h3>⚠️ Erreur : Code de traçabilité QR non référencé ou invalide (Hash introuvable).</h3>", 404

        pdf_bin = build_passport_pdf(block, hash_proof)
        
        # Envoi propre du flux pour affichage direct à l'écran du consommateur
        response = make_response(pdf_bin)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'inline; filename=Fraise_Tracabilite_{lot_id_from_hash(hash_proof)}.pdf'
        
        return response

    except Exception as e:
        return f"<h3>❌ Erreur technique lors du chargement du passeport de traçabilité : {str(e)}</h3>", 500


@app.route('/download_report/<hash_proof>')
def download_report(hash_proof):
    """
    Identique à /trace mais force le téléchargement du PDF (attachment)
    au lieu de l'afficher dans le navigateur (inline).
    Utilisé par le bouton "Télécharger le rapport (PDF)" du dashboard.
    """
    try:
        # --- Message d'erreur clair si le hash reçu n'a pas le bon format ---
        if not is_valid_tx_hash(hash_proof):
            return (f"<h3>⚠️ Format de hash invalide reçu : '{hash_proof}'. "
                     f"Un hash de transaction valide doit être préfixé '0x' et contenir "
                     f"64 caractères hexadécimaux (SHA-256), soit 66 caractères au total.</h3>"), 400

        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
        db = client.agri_agent_chain
        db_collection = db.blockchain_ledger

        block = db_collection.find_one({"hash": hash_proof}, {'_id': 0})

        if not block:
            return f"<h3>⚠️ Erreur : Hash introuvable dans le ledger ('{hash_proof}').</h3>", 404

        pdf_bin = build_passport_pdf(block, hash_proof)

        response = make_response(pdf_bin)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=Rapport_AgriAgentChain_{lot_id_from_hash(hash_proof)}.pdf'

        return response

    except Exception as e:
        return f"<h3>❌ Erreur technique lors de la génération du rapport PDF : {str(e)}</h3>", 500


if __name__ == '__main__':
    app.run(debug=True, port=5002)