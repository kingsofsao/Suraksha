import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_connection, init_db
from app.engine.pipeline import ProcessingPipeline
from app.ml.classifier import Classifier
from app.ml.train import train_and_evaluate
from app.routes import emails, analytics, simulation
from app.routes.simulation import SimState

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
DATASET_PATH = os.path.join(BASE_DIR, "data", "sample_training_data.csv")
DB_PATH = os.path.join(BASE_DIR, "suraksha.db")


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = get_connection(DB_PATH)
    init_db(conn)

    label_model_path = os.path.join(MODELS_DIR, "label_model.joblib")
    if not os.path.exists(label_model_path):
        train_and_evaluate(DATASET_PATH, MODELS_DIR)

    classifier = Classifier(MODELS_DIR)
    app.state.pipeline = ProcessingPipeline(conn, classifier)
    app.state.sim_state = SimState()
    yield


app = FastAPI(title="Suraksha", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(emails.router)
app.include_router(analytics.router)
app.include_router(simulation.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "product": "Suraksha"}
