"""Reproduce the notebook's gradient boosting pipeline from the local landmark CSV."""

import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def fit_classifier():
    path = Path(__file__).parent / "Machine Learning Code" / "coords.csv"
    columns = [f"{axis}{i}" for i in range(1, 34) for axis in "XYZ"]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != ["Class", *columns]:
            raise ValueError("Expected Class and 33 ordered XYZ landmarks")
        rows = list(reader)

    features = np.asarray([row[1:] for row in rows], dtype=float)
    labels = [row[0] for row in rows]
    train_x, _, train_y, _ = train_test_split(
        features, labels, test_size=0.3, random_state=42
    )
    model = make_pipeline(StandardScaler(), GradientBoostingClassifier(random_state=42))
    return model.fit(train_x, train_y)
