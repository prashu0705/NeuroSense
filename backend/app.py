from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import math

app = FastAPI(title="NeuroSense Research API", version="0.1.0",
              description="Research-only API. No diagnosis or treatment advice.")

class FeaturePayload(BaseModel):
    track: Literal["parkinsons", "mci_dementia", "multiple_sclerosis", "stroke_aphasia", "brain_lesions_mrs"]
    features: dict[str, float] = Field(default_factory=dict)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/validate-payload")
def validate_payload(payload: FeaturePayload):
    if not payload.features:
        raise HTTPException(status_code=422, detail="At least one feature is required")
    if not all(math.isfinite(v) for v in payload.features.values()):
        raise HTTPException(status_code=422, detail="Features must be finite")
    return {"accepted": True, "track": payload.track, "feature_count": len(payload.features),
            "message": "Payload validated; no prediction generated."}
