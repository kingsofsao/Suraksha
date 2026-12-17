import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

from app.database import get_connection, init_db
from app.ml.classifier import Classifier
from app.ml.train import train_and_evaluate
from app.engine.pipeline import ProcessingPipeline

DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_training_data.csv")


@pytest.fixture(scope="session")
def trained_models_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("models")
    train_and_evaluate(DATASET_PATH, str(out))
    return str(out)


@pytest.fixture
def classifier(trained_models_dir):
    return Classifier(trained_models_dir)


@pytest.fixture
def db_conn():
    conn = get_connection(":memory:")
    init_db(conn)
    yield conn
    conn.close()


@pytest.fixture
def pipeline(db_conn, classifier):
    return ProcessingPipeline(db_conn, classifier)
