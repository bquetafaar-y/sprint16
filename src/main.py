from fastapi import FastAPI, HTTPException, BackgroundTasks
from contextlib import asynccontextmanager
import joblib
from pathlib import Path
import pandas as pd
from uuid import uuid4
from datetime import datetime, timezone 
from src.schemas import TransactionSchema, PredictionResponseSchema

MODEL_PATH = Path("models/model.joblib")
LOG_PATH = Path("logs/suspicious_transactions.log")

@asynccontextmanager
async def lifespan(app: FastAPI):
    if MODEL_PATH.exists():
        app.state.model = joblib.load(MODEL_PATH)
    else:
        app.state.model = None
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/health")
def ready():
    if app.state.model is None:
        raise HTTPException(status_code=503, detail="not ready")
    return {"status": "ok", "model_loaded": True}

def get_risk_level(probability: float):
    if probability < 0.3:
        return "LOW"
    elif probability < 0.7:
        return "MEDIUM"
    else:
        return "HIGH"

@app.post("/v1/predict", response_model=PredictionResponseSchema)
def predict(transaction: TransactionSchema, background_tasks: BackgroundTasks):
    data = pd.DataFrame([transaction.model_dump(mode="json")])
    probability = round(float(app.state.model.predict_proba(data)[0, 1]), 4)

    response = PredictionResponseSchema(
        transaction_id= uuid4(),
        timestamp= datetime.now(timezone.utc),
        is_fraud= probability >= 0.5,
        fraud_probability= round(probability, 4),
        risk_level= get_risk_level(probability),
    )

    if response.risk_level == "HIGH":
        background_tasks.add_task(log_suspicious_transaction, transaction, prediction=response)

    return response

def log_suspicious_transaction(transaction: TransactionSchema, prediction: PredictionResponseSchema):
    LOG_PATH.parent.mkdir(exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as log_file:
        log_file.write(f"{datetime.now(timezone.utc).isoformat()} - Transaction: {transaction.model_dump(mode='json')},Prediction: {prediction.model_dump(mode='json')}\n")

@app.post("/v1/predict/batch", response_model=list[PredictionResponseSchema])
def predict_batch(transactions: list[TransactionSchema], background_tasks: BackgroundTasks):
    if len(transactions) > 50:
        raise HTTPException(status_code=400, detail="Batch size exceeds the limit of 50 transactions.")
    return [predict(transaction, background_tasks) for transaction in transactions]
