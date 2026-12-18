import os
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Retail purchase inactivity")
origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,https://ecommerce-churn-predictor.vercel.app",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
model = joblib.load(Path(__file__).with_name("churn_model.pkl"))


class CustomerData(BaseModel):
    days_since_purchase: int = Field(ge=0, le=180)
    order_count: int = Field(ge=1)
    total_spend: float = Field(gt=0, allow_inf_nan=False)


@app.post("/", include_in_schema=False)
@app.post("/predict")
def predict_churn(data: CustomerData):
    inputs = pd.DataFrame([data.model_dump()], columns=model.feature_names_in_)
    probability = float(model.predict_proba(inputs)[0, 1])
    return {
        "churn_prediction": int(probability >= 0.5),
        "inactivity_probability": probability,
        "horizon_days": 90,
    }
