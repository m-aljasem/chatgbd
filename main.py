"""
ChatGBD - FastAPI Backend
REST API for the ChatGBD AI Agent platform.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import pandas as pd
from pathlib import Path
import logging
import sys

sys.path.append(str(Path(__file__).parent))

from agents.data_agent import DataCleaningAgent
from agents.viz_agent import VisualizationAgent
from agents.insight_agent import InsightAgent
from utils.io_utils import load_data, validate_schema, harmonize_data, get_data_summary

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="ChatGBD API",
    description="AI Agent Platform for GBD Data Analysis",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (use database in production)
data_store = {}


class QuestionRequest(BaseModel):
    question: str
    return_visualization: bool = True


class CleanDataRequest(BaseModel):
    auto_clean: bool = True


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "ChatGBD API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/api/upload",
            "clean": "/api/clean",
            "question": "/api/question",
            "summary": "/api/summary"
        }
    }


@app.post("/api/upload")
async def upload_data(file: UploadFile = File(...)):
    """
    Upload and load a dataset.
    
    Returns:
        JSON with dataset info and ID
    """
    try:
        # Save file temporarily
        file_type = file.filename.split('.')[-1]
        temp_path = f"/tmp/{file.filename}"
        
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Load data
        df = load_data(temp_path, file_type=file_type)
        
        # Validate schema
        is_valid, warnings = validate_schema(df, strict=False)
        
        # Store in memory (use session/DB in production)
        import uuid
        data_id = str(uuid.uuid4())
        data_store[data_id] = {
            'df': df,
            'cleaned_df': None,
            'cleaning_log': None
        }
        
        # Clean up
        Path(temp_path).unlink()
        
        return JSONResponse({
            "success": True,
            "data_id": data_id,
            "shape": df.shape,
            "columns": list(df.columns),
            "schema_valid": is_valid,
            "warnings": warnings
        })
    
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/clean/{data_id}")
async def clean_data(data_id: str, request: CleanDataRequest = CleanDataRequest()):
    """
    Clean and harmonize a dataset.
    
    Args:
        data_id: ID of the dataset to clean
        request: CleanDataRequest with options
        
    Returns:
        JSON with cleaning log
    """
    if data_id not in data_store:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        df = data_store[data_id]['df']
        cleaning_agent = DataCleaningAgent()
        cleaned_df, log = cleaning_agent.clean_dataframe(df, auto_clean=request.auto_clean)
        
        data_store[data_id]['cleaned_df'] = cleaned_df
        data_store[data_id]['cleaning_log'] = log
        
        return JSONResponse({
            "success": True,
            "cleaning_log": log,
            "shape_after": cleaned_df.shape
        })
    
    except Exception as e:
        logger.error(f"Cleaning error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/question/{data_id}")
async def answer_question(data_id: str, request: QuestionRequest):
    """
    Answer a natural-language question about the data.
    
    Args:
        data_id: ID of the dataset
        request: QuestionRequest with question and options
        
    Returns:
        JSON with answer, reasoning, and optional visualization data
    """
    if data_id not in data_store:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        # Use cleaned data if available
        df = data_store[data_id].get('cleaned_df') or data_store[data_id]['df']
        
        insight_agent = InsightAgent(df=df)
        result = insight_agent.answer_question(
            request.question,
            return_visualization=request.return_visualization
        )
        
        # Convert Plotly figure to JSON if present
        vis_json = None
        if result.get('visualization'):
            vis_json = result['visualization'].to_json()
        
        return JSONResponse({
            "success": True,
            "answer": result['answer'],
            "reasoning": result.get('reasoning', []),
            "visualization": vis_json,
            "code_executed": result.get('code_executed', [])
        })
    
    except Exception as e:
        logger.error(f"Question error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/summary/{data_id}")
async def get_summary(data_id: str):
    """
    Get dataset summary statistics.
    
    Args:
        data_id: ID of the dataset
        
    Returns:
        JSON with summary statistics
    """
    if data_id not in data_store:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    try:
        df = data_store[data_id].get('cleaned_df') or data_store[data_id]['df']
        summary = get_data_summary(df)
        return JSONResponse({
            "success": True,
            "summary": summary
        })
    
    except Exception as e:
        logger.error(f"Summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

