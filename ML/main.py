from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import time
from typing import Optional

from config import HOST, PORT, DEBUG, ROBOFLOW_API_KEY, ROBOFLOW_PROJECT_ID, CONFIDENCE_THRESHOLD, RUN_MODE, MODEL_SOURCE, DEMO_DEFAULT_SEVERITY_FILTER, DEMO_MIN_BBOX_AREA_PERCENT
from models import InferenceRequest, InferenceResponse, Detection
from utils import (
    validate_image,
    get_image_dimensions,
    send_to_roboflow,
    parse_roboflow_detections,
    filter_detections_by_severity,
    suppress_noisy_detections
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Pothole Detection ML Service",
    description="FastAPI-based ML inference service for pothole detection using Roboflow",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Validate configuration on startup"""
    logger.info("Starting Pothole Detection Service...")
    logger.info(f"Run mode: {RUN_MODE}")
    logger.info(f"Default confidence threshold: {CONFIDENCE_THRESHOLD}")
    logger.info(f"Model source: {MODEL_SOURCE}")
    
    # Critical validation: check required credentials
    if not ROBOFLOW_API_KEY:
        logger.critical("ROBOFLOW_API_KEY not configured. Service cannot start.")
        raise RuntimeError("ROBOFLOW_API_KEY is required but not set in environment variables.")
    
    if not ROBOFLOW_PROJECT_ID:
        logger.critical("ROBOFLOW_PROJECT_ID not configured. Service cannot start.")
        raise RuntimeError("ROBOFLOW_PROJECT_ID is required but not set in environment variables.")
    
    logger.info("Service started successfully")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Pothole Detection ML Service",
        "version": "1.0.0"
    }

@app.post("/infer", response_model=InferenceResponse)
async def infer(
    file: UploadFile = File(..., description="Image file (JPEG, PNG, BMP)"),
    confidence_threshold: float = Form(default=0.5, ge=0.0, le=1.0, description="Confidence threshold (0-1)"),
    severity_filter: Optional[str] = Form(default=None, description="Filter by severity: 'low', 'medium', 'high', 'critical'")
):
    """
    Run inference on uploaded image
    
    - **file**: Image file to analyze
    - **confidence_threshold**: Filter detections by confidence score (default: 0.5)
    - **severity_filter**: Filter detections by severity level (optional)
    
    Returns normalized JSON with detected potholes and their severity levels
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing inference request for file: {file.filename}")
        
        # Validate severity_filter if provided
        if severity_filter:
            valid_severity_levels = {"low", "medium", "high", "critical"}
            if severity_filter not in valid_severity_levels:
                logger.error(f"Invalid severity_filter: {severity_filter}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid severity_filter '{severity_filter}'. Must be one of: {valid_severity_levels}"
                )
        
        # Read image data
        image_data = await file.read()
        
        # Validate image with improved format error handling
        is_valid, error_msg = validate_image(image_data)
        if not is_valid:
            logger.error(f"Image validation failed: {error_msg}")
            # Improve format error messaging
            if "format" in error_msg.lower():
                error_msg = f"{error_msg}. Please convert to JPEG, PNG, or BMP format."
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Get image dimensions
        image_width, image_height = get_image_dimensions(image_data)
        image_area = image_width * image_height
        logger.info(f"Image dimensions: {image_width}x{image_height}")
        
        # Determine effective confidence threshold based on run mode
        if RUN_MODE == "demo":
            effective_confidence_threshold = confidence_threshold
            logger.debug(f"Demo mode: using request confidence threshold {effective_confidence_threshold}")
        else:
            effective_confidence_threshold = CONFIDENCE_THRESHOLD
            logger.debug(f"Production mode: using config confidence threshold {effective_confidence_threshold}")
        
        # Send to Roboflow API
        logger.info("Sending image to Roboflow API...")
        roboflow_response = send_to_roboflow(image_data)
        logger.info(f"Roboflow response: {len(roboflow_response.get('predictions', []))} detections found")
        
        # Parse detections and filter by confidence
        detections = parse_roboflow_detections(
            roboflow_response,
            (image_width, image_height),
            effective_confidence_threshold
        )
        logger.info(f"After confidence filtering: {len(detections)} detections")
        reason = None
        
        # Apply noise suppression in demo mode
        if RUN_MODE == "demo":
            suppressed_before = len(detections)
            detections, suppressed_count = suppress_noisy_detections(detections, image_area, DEMO_MIN_BBOX_AREA_PERCENT)
            if suppressed_count > 0:
                logger.info(f"Noise suppression: removed {suppressed_count} tiny bboxes in demo mode")
        
        # Apply demo default severity filter if no filter specified
        if RUN_MODE == "demo" and not severity_filter and DEMO_DEFAULT_SEVERITY_FILTER:
            effective_severity_filter = DEMO_DEFAULT_SEVERITY_FILTER
            logger.info(f"Applying demo default severity filter: {effective_severity_filter}")
        else:
            effective_severity_filter = severity_filter
        
        # Filter by severity if specified
        before_severity = len(detections)
        if effective_severity_filter:
            detections = filter_detections_by_severity(detections, effective_severity_filter)
            logger.info(f"After severity filtering: {len(detections)} detections")
        
        # Determine reason if no detections
        if len(detections) == 0:
            if before_severity > 0:
                reason = f"No detections met severity threshold '{effective_severity_filter}'"
            elif effective_confidence_threshold > CONFIDENCE_THRESHOLD:
                reason = f"No detections above confidence threshold {effective_confidence_threshold:.0%}"
            else:
                reason = "No potholes detected in image"
            logger.info(f"No detections: {reason}")
        
        # Calculate processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Build response
        response = InferenceResponse(
            success=True,
            image_info={
                "width": image_width,
                "height": image_height,
                "area": image_area,
                "filename": file.filename
            },
            detections_count=len(detections),
            detections=detections,
            model_info={
                "source": MODEL_SOURCE,
                "project_id": ROBOFLOW_PROJECT_ID
            },
            processing_time_ms=processing_time_ms,
            reason=reason
        )
        
        logger.info(f"Inference completed successfully. Found {len(detections)} potholes in {processing_time_ms:.2f}ms")
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        processing_time_ms = (time.time() - start_time) * 1000
        logger.error(f"Inference error: {str(e)}", exc_info=True)
        return InferenceResponse(
            success=False,
            image_info={},
            detections_count=0,
            detections=[],
            model_info={
                "source": MODEL_SOURCE,
                "project_id": ROBOFLOW_PROJECT_ID
            },
            processing_time_ms=processing_time_ms,
            error=str(e)
        )

@app.post("/batch_infer")
async def batch_infer(files: list[UploadFile] = File(...), confidence_threshold: float = Form(default=0.5)):
    """
    Run inference on multiple images in batch
    
    Returns list of inference results for each image
    """
    results = []
    
    for file in files:
        try:
            logger.info(f"Processing batch file: {file.filename}")
            
            image_data = await file.read()
            
            is_valid, error_msg = validate_image(image_data)
            if not is_valid:
                results.append({
                    "filename": file.filename,
                    "success": False,
                    "error": error_msg
                })
                continue
            
            image_width, image_height = get_image_dimensions(image_data)
            roboflow_response = send_to_roboflow(image_data)
            
            detections = parse_roboflow_detections(
                roboflow_response,
                (image_width, image_height),
                confidence_threshold
            )
            
            results.append({
                "filename": file.filename,
                "success": True,
                "image_info": {
                    "width": image_width,
                    "height": image_height
                },
                "detections_count": len(detections),
                "detections": [d.dict() for d in detections]
            })
        
        except Exception as e:
            logger.error(f"Batch processing error for {file.filename}: {str(e)}")
            results.append({
                "filename": file.filename,
                "success": False,
                "error": str(e)
            })
    
    return {"batch_results": results}

@app.get("/config")
async def get_config():
    """Get service configuration (non-sensitive)"""
    return {
        "roboflow_project_id": ROBOFLOW_PROJECT_ID,
        "severity_thresholds": {
            "low": "< 1% of image",
            "medium": "1-5% of image",
            "high": "5-15% of image",
            "critical": ">= 15% of image"
        },
        "supported_formats": ["jpeg", "jpg", "png", "bmp"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG,
        log_level="info"
    )
