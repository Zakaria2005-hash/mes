import os
import sys
from pathlib import Path
from datetime import datetime

import django
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split


FEATURE_ORDER = [
    "charge_machine",
    "taux_historique_retard",
    "disponibilite_machine",
    "ratio_quantite",
]


def setup_django():
    """
    Permet d'exécuter ce script directement depuis le terminal.
    """
    base_dir = Path(__file__).resolve().parents[2]
    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Piloteage_indus.settings")
    django.setup()


def build_dataset_from_db():
    """
    Construit un dataset à partir des OF terminés réels.
    """
    from production.models import OrdreFabrication
    from .features import extraire_features

    ofs_termines = OrdreFabrication.objects.filter(statut="COMPLETED").select_related("machine")

    X, y = [], []
    for of in ofs_termines:
        features = extraire_features(of)
        X.append([float(features.get(name, 0.0)) for name in FEATURE_ORDER])
        y.append(1 if getattr(of, "est_en_retard", False) else 0)

    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.int64)
    return X, y


def build_mock_dataset(n_samples=1000):
    """
    Dataset synthétique si la base réelle est insuffisante.
    """
    np.random.seed(42)

    charge_machine = np.random.uniform(0.0, 1.0, n_samples)
    taux_historique_retard = np.random.uniform(0.0, 1.0, n_samples)
    disponibilite_machine = np.random.uniform(0.0, 1.0, n_samples)
    ratio_quantite = np.random.uniform(0.0, 1.0, n_samples)

    df = pd.DataFrame(
        {
            "charge_machine": charge_machine,
            "taux_historique_retard": taux_historique_retard,
            "disponibilite_machine": disponibilite_machine,
            "ratio_quantite": ratio_quantite,
        }
    )

    risque = (
        (df["charge_machine"] * 1.6)
        + (df["taux_historique_retard"] * 1.8)
        + (df["ratio_quantite"] * 1.1)
        - (df["disponibilite_machine"] * 1.4)
    )

    seuil = risque.median()
    y = (risque > seuil).astype(int).to_numpy()

    X = df[FEATURE_ORDER].to_numpy(dtype=np.float64)
    return X, y


def entrainer_modele():
    """
    Entraîne le modèle et sauvegarde model.pkl avec joblib.
    """
    setup_django()

    model_path = Path(__file__).resolve().parent / "model.pkl"

    try:
        X, y = build_dataset_from_db()

        if len(X) < 10 or len(np.unique(y)) < 2:
            raise ValueError("Pas assez de données réelles pour entraîner un modèle fiable.")

        source = "real_db"

    except Exception as exc:
        print(f"⚠️ Données réelles insuffisantes ({exc}), passage en mode mock.")
        X, y = build_mock_dataset(1000)
        source = "mock"

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    modele = RandomForestClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42,
        class_weight="balanced",
    )
    modele.fit(X_train, y_train)

    y_pred = modele.predict(X_test)

    print("=== Rapport d'évaluation du modèle ===")
    print(classification_report(y_test, y_pred, target_names=["À temps", "En retard"]))

    bundle = {
        "model": modele,
        "feature_order": FEATURE_ORDER,
        "source": source,
        "trained_at": datetime.now().isoformat(timespec="seconds"),
    }

    joblib.dump(bundle, model_path)
    print(f"💾 Modèle sauvegardé dans : {model_path}")
    return modele


if __name__ == "__main__":
    entrainer_modele()
