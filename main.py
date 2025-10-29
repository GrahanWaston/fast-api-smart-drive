import os
from typing import List
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from connection.database import get_db, init_db, save_activity_log
from routers import directories, documents, metadata, auth, organizations, departments, activity
import time
import json
import logging
from sqlalchemy.orm import Session

init_db()
app = FastAPI()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],  
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware untuk auto-logging semua request"""
    start_time = time.time()
    
    client_ip = request.client.host if request.client else "Unknown"
    method = request.method
    path = request.url.path
    query_params = dict(request.query_params) if request.query_params else None
    
    user_id = None
    try:
        auth_header = request.headers.get("authorization")
        if auth_header:
            pass
    except:
        pass
    
    try:
        response = await call_next(request)
    except Exception as e:
        process_time = time.time() - start_time
        log_data = {
            "method": method,
            "path": path,
            "status_code": 500,
            "duration_ms": process_time * 1000,
            "client_ip": client_ip,
            "user_id": user_id,
            "query_params": json.dumps(query_params) if query_params else None,
            "response_status": "error"
        }
        save_activity_log(log_data)
        raise
    
    process_time = time.time() - start_time
    
    log_data = {
        "method": method,
        "path": path,
        "status_code": response.status_code,
        "duration_ms": process_time * 1000,
        "client_ip": client_ip,
        "user_id": user_id,
        "query_params": json.dumps(query_params) if query_params else None,
        "response_status": "success" if 200 <= response.status_code < 300 else "failed"
    }
    
    save_activity_log(log_data)
    
    logger.info(f"✅ {method} {path} - Status: {response.status_code} - Duration: {process_time*1000:.2f}ms - IP: {client_ip}")
    
    return response


app.include_router(directories.router)
app.include_router(documents.router)
app.include_router(metadata.router)
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(departments.router)
app.include_router(activity.router)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000)) 
    uvicorn.run(app, host="0.0.0.0", port=port)