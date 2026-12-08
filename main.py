from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware # 🆕 NOUVEL IMPORT
from pydantic import BaseModel
from scanner import perform_full_scan
from database import save_scan, get_all_scans, get_scan_report

app = FastAPI(title="Cerberus AI API")

# 🆕 Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En prod, on mettrait l'URL exacte de ton site
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScanRequest(BaseModel):
    target: str

@app.post("/scan")
def launch_scan(request: ScanRequest):
    result = perform_full_scan(request.target)
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    save_scan(result["target"], result["report"])
    return result

@app.get("/history")
def history():
    return get_all_scans()

@app.get("/history/{scan_id}")
def history_detail(scan_id: int):
    report = get_scan_report(scan_id)
    if not report:
        raise HTTPException(status_code=404, detail="Rapport introuvable")
    return {"report": report}