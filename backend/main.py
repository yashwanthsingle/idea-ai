import os
import time
import uuid
from fastapi import FastAPI, Request, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .database import (
    init_db, store_search_history, get_search_history, clear_search_history,
    increment_usage, get_usage_stats, store_feedback,
    store_dataset, get_dataset, store_blueprint, 
    get_existing_blueprint, get_all_blueprints, get_blueprint_by_id
)
from .services import kaggle_service, mistral_service, data_service, huggingface_service

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/api/search")
def search(q: str = ""):
    query = q.strip()
    store_search_history(query)
    datasets = kaggle_service.search_datasets(query)
    for d in datasets:
        store_dataset(d)
    return datasets

@app.get("/api/huggingface/search")
def huggingface_search(q: str = ""):
    query = q.strip()
    store_search_history(query)
    datasets = huggingface_service.search_datasets(query)
    for d in datasets:
        store_dataset(d)
    return datasets

@app.get("/api/huggingface/dataset/{ref:path}")
def huggingface_dataset_details(ref: str):
    dataset = get_dataset(ref)
    if not dataset:
        external_data = huggingface_service.get_dataset_details(ref)
        store_dataset(external_data)
        dataset = get_dataset(ref)
    return dataset

@app.get("/api/dataset/{owner}/{name}")
def get_dataset_details(owner: str, name: str):
    ref = f"{owner}/{name}"
    dataset = get_dataset(ref)
    if not dataset:
        external_data = kaggle_service.get_dataset_details(owner, name)
        store_dataset(external_data)
        dataset = get_dataset(ref)
    return dataset

class BlueprintRequest(BaseModel):
    datasetRef: str

class FeedbackRequest(BaseModel):
    name: str
    email: str
    message: str

@app.post("/api/feedback")
def submit_feedback(req: FeedbackRequest):
    store_feedback(req.name, req.email, req.message)
    return {"status": "received"}

@app.post("/api/blueprint")
def generate_blueprint(req: BlueprintRequest):
    dataset_ref = req.datasetRef
    if not dataset_ref:
        raise HTTPException(status_code=400, detail="datasetRef is required")
    
    dataset = get_dataset(dataset_ref)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found. Please search for it first.")
        
    existing_blueprint = get_existing_blueprint(dataset_ref)
    if existing_blueprint:
        return {
            "id": existing_blueprint["id"],
            "dataset": dataset,
            "summary": existing_blueprint["summary"],
            "ideas": existing_blueprint["ideas"],
            "roadmap": existing_blueprint["roadmap"],
            "visualizations": existing_blueprint["visualizations"],
            "resume": existing_blueprint["resume"],
            "research": existing_blueprint["research"],
            "patents": existing_blueprint["patents"],
            "createdAt": existing_blueprint["createdAt"]
        }
        
    generated = mistral_service.generate_blueprint(dataset)
    
    blueprint_id = f"memory-{int(time.time()*1000)}"
    generated["id"] = blueprint_id
    generated["datasetRef"] = dataset_ref
    
    store_blueprint(generated)
    
    return {
        "id": blueprint_id,
        "dataset": dataset,
        "summary": generated["summary"],
        "ideas": generated["ideas"],
        "roadmap": generated["roadmap"],
        "visualizations": generated["visualizations"],
        "resume": generated["resume"],
        "research": generated["research"],
        "patents": generated["patents"],
        "createdAt": generated.get("createdAt")
    }

@app.post("/api/upload")
async def upload_dataset(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        dataset_data = data_service.parse_file_bytes(contents, file.filename)
        
        # Generate unique ref
        ref_id = f"custom/{uuid.uuid4().hex[:8]}"
        dataset_data["ref"] = ref_id
        
        store_dataset(dataset_data)
        
        return dataset_data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class CustomSourceRequest(BaseModel):
    url: str

@app.post("/api/custom-source")
def add_custom_source(req: CustomSourceRequest):
    try:
        dataset_data = data_service.parse_remote_url(req.url)
        
        ref_id = f"custom/{uuid.uuid4().hex[:8]}"
        dataset_data["ref"] = ref_id
        dataset_data["url"] = req.url
        
        store_dataset(dataset_data)
        
        return dataset_data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/dataset/{owner}/{name}/preview")
def get_dataset_preview(owner: str, name: str):
    ref = f"{owner}/{name}"
    dataset = get_dataset(ref)
    if not dataset or not dataset.get("preview_json"):
        raise HTTPException(status_code=404, detail="Preview not available for this dataset")
    import json
    return json.loads(dataset["preview_json"])

@app.get("/api/history")
def history():
    return get_search_history()

@app.delete("/api/history")
def delete_history():
    clear_search_history()
    return {"status": "cleared"}

@app.get("/api/history/clear")
def clear_history_get():
    clear_search_history()
    return {"status": "cleared"}

@app.post("/api/usage/visit")
def visit():
    increment_usage('visitors', 1)
    return {"status": "recorded"}

@app.get("/api/usage")
def usage():
    stats = get_usage_stats()
    return {"visitors": stats.get('visitors', 0)}

@app.get("/api/blueprints")
def saved_blueprints():
    return get_all_blueprints()

@app.get("/api/blueprint/{id}")
def single_blueprint(id: str):
    blueprint = get_blueprint_by_id(id)
    if not blueprint:
        raise HTTPException(status_code=404, detail="Blueprint not found")
    return blueprint

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": time.time()}

# Mount frontend directory for static serving
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
