from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse, Response
import os, uuid

app = FastAPI(title="Bordado IA API")
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

ALLOWED = {"image/png","image/jpeg","image/svg+xml"}
MAX_MB = 10

@app.get("/api/embroidery/health")
def health():
    return {"ok": True}

@app.post("/api/embroidery/vectorize")
async def vectorize(image: UploadFile = File(...), removeBackground: bool = Form(False)):
    if image.content_type not in ALLOWED:
        raise HTTPException(415, "Formato não suportado")
    content = await image.read()
    if len(content) > MAX_MB*1024*1024:
        raise HTTPException(413, "Arquivo muito grande (max 10MB)")
    pid = str(uuid.uuid4())
    folder = os.path.join(DATA_DIR, pid)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, image.filename or "upload.png"), "wb") as f:
        f.write(content)
    # SVG de exemplo (mock de prévia)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" stroke="black" fill="none"/></svg>'
    with open(os.path.join(folder, "vectorized.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    return {"ok": True, "projectId": pid, "svgReady": True}

@app.get("/api/embroidery/svg")
def get_svg(projectId: str):
    path = os.path.join(DATA_DIR, projectId, "vectorized.svg")
    if not os.path.exists(path):
        raise HTTPException(404, "SVG não encontrado")
    with open(path, "rb") as f:
        return Response(f.read(), media_type="image/svg+xml")

@app.get("/api/embroidery/simulate")
def simulate(projectId: str):
    return {"ok": True, "projectId": projectId, "stitches": 18456, "timeMinutes": 12, "colorChanges": 3}

@app.post("/api/embroidery/export")
async def export(projectId: str = Form(...), format: str = Form("DST")):
    folder = os.path.join(DATA_DIR, projectId)
    os.makedirs(folder, exist_ok=True)
    out_name = f"output.{format.lower()}"
    out_path = os.path.join(folder, out_name)
    with open(out_path, "wb") as f:
        f.write(b"Bordado IA placeholder\n")
    return {"ok": True, "downloadUrl": f"/api/embroidery/download?projectId={projectId}&name={out_name}"}

@app.get("/api/embroidery/download")
def download(projectId: str, name: str):
    path = os.path.join(DATA_DIR, projectId, name)
    if not os.path.exists(path):
        return JSONResponse(status_code=404, content={"ok": False})
    return FileResponse(path, media_type="application/octet-stream", filename=name)
