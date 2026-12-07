from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from scanner import perform_full_scan

app = FastAPI(title="Cerberus AI API")

class ScanRequest(BaseModel):
    target: str

@app.post("/scan")
def launch_scan(request: ScanRequest):
    # En production, on vérifierait ici la clé de licence de l'utilisateur !
    print(f"[*] Nouvelle requête de scan reçue pour : {request.target}")
    
    # On lance le scan (attention, c'est bloquant, ça prend ~30 sec)
    result = perform_full_scan(request.target)
    
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
        
    return result

@app.get("/health")
def health_check():
    return {"status": "ok", "app": "Cerberus AI"}