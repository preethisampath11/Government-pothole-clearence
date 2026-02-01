from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class BoundingBox(BaseModel):
    """Bounding box for a detection result"""
    x: float = Field(..., description="X coordinate of bounding box center")
    y: float = Field(..., description="Y coordinate of bounding box center")
    width: float = Field(..., description="Width of bounding box in pixels")
    height: float = Field(..., description="Height of bounding box in pixels")

class Detection(BaseModel):
    """Individual pothole detection result"""
    class_name: str = Field(..., description="Detection class (e.g., 'pothole')")
    confidence: float = Field(..., description="Confidence score (0-1)")
    bbox: BoundingBox = Field(..., description="Bounding box with x, y, width, height")
    bbox_area: float = Field(..., description="Area of bounding box in pixels")
    severity: Literal["low", "medium", "high", "critical"] = Field(..., description="Severity level")
    severity_score: float = Field(..., description="Normalized severity score (0-1)")

class InferenceRequest(BaseModel):
    """Request model for inference endpoint.
    
    Intended for future JSON-based inference requests and API documentation clarity.
    """
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0, description="Confidence filter (0-1)")
    severity_filter: Optional[str] = Field(default=None, description="Filter by severity: 'low', 'medium', 'high', 'critical'")

class InferenceResponse(BaseModel):
    """Response model for inference endpoint"""
    success: bool = Field(..., description="Whether inference was successful")
    image_info: "ImageInfo" = Field(..., description="Original image dimensions and metadata")
    detections_count: int = Field(..., description="Total number of detections after filtering")
    detections: List[Detection] = Field(default_factory=list, description="Filtered detection results")
    model_info: "ModelInfo" = Field(default_factory=dict, description="Model metadata (source and project ID)")
    processing_time_ms: float = Field(default=0.0, description="Request processing time in milliseconds")
    reason: Optional[str] = Field(default=None, description="Explanation when no detections found (e.g., filtered by confidence/severity)")
    error: Optional[str] = Field(default=None, description="Error message if inference failed")

class ImageInfo(BaseModel):
    """Image metadata for inference response"""
    width: int = Field(..., description="Image width in pixels")
    height: int = Field(..., description="Image height in pixels")
    area: int = Field(..., description="Total image area in pixels")
    filename: Optional[str] = Field(default=None, description="Original image filename")

class ModelInfo(BaseModel):
    """Model metadata for inference response"""
    source: str = Field(..., description="Model source identifier")
    project_id: str = Field(..., description="Model project ID")
