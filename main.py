# ==========================================
# STDLIB
# ==========================================
import hashlib
import logging
import re
import sqlite3
from contextlib import asynccontextmanager

# ==========================================
# THIRD-PARTY
# ==========================================
import requests as http_requests
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel

# ==========================================
# LOCAL
# ==========================================
from auth import (
    ALGORITHM,
    DB_FILE,
    SECRET_KEY,
    Token,
    UserCreate,
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
)
from database import (
    add_alert,
    add_asset,
    count_user_scans,
    get_all_scans,
    get_benchmark_avg,
    get_scan_meta,
    get_scan_report,
    get_schedule,
    get_user_assets,
    get_user_webhook,
    has_used_trial,
    record_trial_scan,
    remove_asset,
    save_scan,
    save_schedule,
    set_user_webhook,
    update_asset_frequency,
    verify_asset,
)
from reporter import generate_pdf_report
from scanner import perform_full_scan
from scheduler import start_scheduler, stop_scheduler

# ==========================================
# CONFIGURATION (après les imports)
# ==========================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    start_scheduler()
    yield
    # Shutdown
    stop_scheduler()

app = FastAPI(title="Cerbervs AI API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScanRequest(BaseModel):
    target: str

FREE_SCAN_LIMIT = 3

# Token optionnel pour gérer les invités (essai gratuit)
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)

# ==========================================
# ROUTES D'AUTHENTIFICATION
# ==========================================
@app.post("/auth/register", response_model=Token)
def register(user: UserCreate):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (user.email,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Cet email est déjà enregistré")
    
    hashed_pw = get_password_hash(user.password)
    cursor.execute("INSERT INTO users (email, hashed_password, is_pro) VALUES (?, ?, 0)", (user.email, hashed_pw))
    conn.commit()
    conn.close()
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/auth/login", response_model=Token)
def login(user: UserCreate):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT hashed_password FROM users WHERE email = ?", (user.email,))
    result = cursor.fetchone()
    conn.close()
    
    if not result or not verify_password(user.password, result[0]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou mot de passe incorrect")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):  # noqa: B008
    return current_user

@app.post("/auth/upgrade")
def upgrade_to_pro(current_user: dict = Depends(get_current_user)):  # noqa: B008
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET is_pro = 1 WHERE email = ?", (current_user["email"],))
    conn.commit()
    conn.close()
    return {"message": "Compte mis à jour vers Pro !"}

# ==========================================
# ROUTES DE SCAN (Gère les invités et les connectés)
# ==========================================
@app.post("/scan")
def launch_scan(
    request: ScanRequest, 
    http_request: Request, 
    token: str = Depends(oauth2_scheme_optional)
):
    current_user = None
    
    # 1. Si l'utilisateur a un token, on le connecte
    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            email = payload.get("sub")
            if email:
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                cursor.execute("SELECT email, is_pro FROM users WHERE email = ?", (email,))
                user = cursor.fetchone()
                conn.close()
                if user:
                    current_user = {"email": user[0], "is_pro": bool(user[1])}
        except JWTError:
            pass 

    # 2. Gestion des invités (Essai gratuit sans compte)
    if not current_user:
        client_ip = http_request.client.host if http_request.client else "unknown"
        user_agent = http_request.headers.get("user-agent", "unknown")
        ip_hash = hashlib.sha256(f"{client_ip}{user_agent}".encode()).hexdigest()

        if has_used_trial(ip_hash):
            raise HTTPException(
                status_code=403, 
                detail="Vous avez déjà utilisé votre essai gratuit. Veuillez créer un compte pour continuer."
            )
        record_trial_scan(ip_hash)
    
    # 3. Gestion des utilisateurs connectés (Limite de 3 scans gratuits)
    else:
        scans_effectues = count_user_scans(current_user["email"])
        if not current_user["is_pro"] and scans_effectues >= FREE_SCAN_LIMIT:
            raise HTTPException(status_code=403, detail="Limite gratuite atteinte. Passez à Pro.")

    # 4. Lancement du scan
    result = perform_full_scan(request.target)
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    
    score = 50
    score_match = re.search(r'\[SCORE\]\s*(\d+)', result["report"])
    if score_match:
        score = int(score_match.group(1))

    # On sauvegarde dans l'historique UNIQUEMENT si l'utilisateur est connecté
    if current_user:
        save_scan(current_user["email"], result["target"], score, result["report"])

    return result

# ==========================================
# ROUTES SCHEDULE
# ==========================================
class ScheduleRequest(BaseModel):
    frequency: str
    target: str

current_user_dependency = Depends(get_current_user)

@app.get("/schedule")
def get_user_schedule(current_user: dict = current_user_dependency):
    return get_schedule(current_user["email"])

@app.post("/schedule")
def set_user_schedule(req: ScheduleRequest, current_user: dict = current_user_dependency):
    if not current_user["is_pro"]:
        raise HTTPException(status_code=403, detail="Le scan automatique est réservé aux membres Pro.")
    save_schedule(current_user["email"], req.frequency, req.target)
    return {"message": "Planification enregistrée !"}

# ==========================================
# ROUTES DES ASSETS (INVENTAIRE)
# ==========================================
class AssetRequest(BaseModel):
    target: str

@app.get("/assets")
def list_assets(current_user: dict = current_user_dependency):
    assets = get_user_assets(current_user["email"])
    # Convertir en liste de dicts pour un JSON propre
    return [
        {
            "id": a[0],
            "target": a[1],
            "date_added": a[2],
            "scan_frequency": a[3],
            "verified": bool(a[4]),
            "verification_code": a[5],
            "last_score": a[6],
            "last_scan_date": a[7]
        }
        for a in assets
    ]

@app.post("/assets")
def create_asset(request: AssetRequest, current_user: dict = current_user_dependency):
    if not current_user["is_pro"]:
        # On peut imaginer une limite : gratuit = 1 site, pro = illimité
        existing = get_user_assets(current_user["email"])
        if len(existing) >= 1:
            raise HTTPException(status_code=403, detail="Limite gratuite : 1 site. Passez à Pro pour ajouter plus de sites.")
    
    asset_id = add_asset(current_user["email"], request.target)
    if asset_id is None:
        raise HTTPException(status_code=400, detail="Ce site est déjà dans votre inventaire.")
    
    return {"id": asset_id, "message": "Site ajouté avec succès."}

@app.post("/assets/{asset_id}/verify")
def verify_asset_endpoint(asset_id: int, current_user: dict = current_user_dependency):
    # 1. Récupérer l'asset
    assets = get_user_assets(current_user["email"])
    asset = next((a for a in assets if a[0] == asset_id), None)
    if not asset:
        raise HTTPException(status_code=404, detail="Site introuvable.")
    
    target = asset[1]
    code = asset[5]
    if not code:
        raise HTTPException(status_code=400, detail="Code de vérification manquant.")
    
    # 2. Tenter de vérifier via le fichier .txt ou le DNS TXT
    # On essaie d'abord le fichier .txt sur le site
    file_url = f"http://{target}/cerbervs.txt"
    try:
        r = http_requests.get(file_url, timeout=10)
        if r.status_code == 200 and code in r.text:
            verify_asset(current_user["email"], asset_id)
            return {"verified": True, "method": "file", "message": "Site vérifié avec succès."}
    except http_requests.RequestException as exc:
        logging.getLogger(__name__).warning("Impossible de récupérer le fichier de vérification depuis %s: %s", file_url, exc)
    
    raise HTTPException(
        status_code=400, 
        detail=f"Vérification échouée. Créez un fichier cerbervs.txt à la racine de {target} contenant : {code}"
    )

@app.delete("/assets/{asset_id}")
def delete_asset(asset_id: int, current_user: dict = current_user_dependency):
    success = remove_asset(current_user["email"], asset_id)
    if not success:
        raise HTTPException(status_code=404, detail="Site introuvable.")
    return {"message": "Site supprimé."}

class FrequencyUpdate(BaseModel):
    frequency: str

@app.patch("/assets/{asset_id}/frequency")
def update_frequency(asset_id: int, payload: FrequencyUpdate, current_user: dict = current_user_dependency):
    allowed = ["disabled", "daily", "weekly", "monthly"]
    if payload.frequency not in allowed:
        raise HTTPException(status_code=400, detail=f"Fréquence invalide. Valeurs autorisées : {allowed}")

    # 🆕 Le scan automatique est réservé aux Pro
    if payload.frequency != "disabled" and not current_user["is_pro"]:
        raise HTTPException(status_code=403, detail="Le scan automatique est réservé aux membres Pro (99€/mois).")
    
    success = update_asset_frequency(current_user["email"], asset_id, payload.frequency)
    if not success:
        raise HTTPException(status_code=404, detail="Site introuvable.")
    return {"message": "Fréquence mise à jour.", "frequency": payload.frequency}

# ==========================================
# ROUTES ALERTES & WEBHOOK
# ==========================================
class WebhookRequest(BaseModel):
    webhook_url: str

@app.get("/auth/webhook")
def get_webhook(current_user: dict = current_user_dependency):
    url = get_user_webhook(current_user["email"])
    return {"webhook_url": url or ""}

@app.post("/auth/webhook")
def set_webhook(req: WebhookRequest, current_user: dict = current_user_dependency):
    url = req.webhook_url.strip()
    if url and not url.startswith("https://"):
        raise HTTPException(status_code=400, detail="L'URL du webhook doit commencer par https://")
    set_user_webhook(current_user["email"], url)
    return {"message": "Webhook enregistré.", "webhook_url": url}

@app.post("/alerts/test")
def send_test_alert(current_user: dict = current_user_dependency):
    """Crée une alerte de test qui sera envoyée par le dispatcher."""
    add_alert(
        current_user["email"],
        "test.example.com",
        "test_alert", "warning",
        "🔔 Alerte de test : ceci est un exemple de notification Cerbervs. "
        "En production, vous recevrez des alertes lors des changements critiques."
    )
    return {"message": "Alerte de test créée. Elle sera envoyée dans la prochaine minute."}

# ==========================================
# ROUTES DE BENCHMARK
# ==========================================
@app.get("/benchmark")
def get_benchmark(current_user: dict = current_user_dependency):
    avg = get_benchmark_avg()
    return {"average_score": avg}

# ==========================================
# ROUTES D'HISTORIQUE
# ==========================================
@app.get("/history")
def history(current_user: dict = current_user_dependency):
    if not current_user["is_pro"]:
        raise HTTPException(status_code=403, detail="Fonctionnalité réservée aux membres Pro.")
    return get_all_scans(current_user["email"])

@app.get("/history/{scan_id}")
def history_detail(scan_id: int, current_user: dict = current_user_dependency):
    if not current_user["is_pro"]:
        raise HTTPException(status_code=403, detail="Fonctionnalité réservée aux membres Pro.")
    
    report = get_scan_report(scan_id, current_user["email"])
    if not report:
        raise HTTPException(status_code=404, detail="Rapport introuvable")
    return {"report": report}

@app.get("/history/{scan_id}/pdf")
def download_pdf(scan_id: int, current_user: dict = Depends(get_current_user)):  # noqa: B008
    if not current_user["is_pro"]:
        raise HTTPException(status_code=403, detail="Le rapport PDF est réservé aux membres Pro.")

    report = get_scan_report(scan_id, current_user["email"])
    if not report:
        raise HTTPException(status_code=404, detail="Rapport introuvable.")

    meta = get_scan_meta(scan_id, current_user["email"])
    if not meta:
        raise HTTPException(status_code=404, detail="Métadonnées introuvables.")

    target, scan_date = meta

    pdf_bytes, signature = generate_pdf_report(
        target=target,
        user_email=current_user["email"],
        report_text=report,
        scan_date=scan_date,
    )

    safe_target = target.replace(":", "_").replace("/", "_")

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="cerbervs-{safe_target}-{scan_id}.pdf"',
            "X-Cerbervs-Signature": signature,
        }
    )