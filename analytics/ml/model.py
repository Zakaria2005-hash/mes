"""
Modèle ML — Simulation réaliste des probabilités de retard.
"""

import os
import pickle
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model.pkl')


def _get_simulation_model():
    """
    Modèle de simulation avec des probabilités réalistes.
    Produit des valeurs distribuées sur toute l'échelle 0-100%.
    """
    class SimulationModel:
        def predict_proba(self, X: np.ndarray) -> np.ndarray:
            """
            Calcul du score de risque basé sur les 4 features :
              - charge_machine        (0–1) : poids 0.25
              - taux_historique_retard(0–1) : poids 0.35
              - disponibilite_machine (0–1) : poids 0.25 (inversé : indispo = risque)
              - ratio_quantite        (0–1) : poids 0.15

            Ajout d'un offset de base de 0.15 pour éviter les scores trop bas
            quand les données sont peu renseignées.
            """
            results = []
            for row in X:
                charge, historique, dispo, quantite = row

                # Score brut avec offset de base
                score = (
                    0.15 +                    # ← offset de base réaliste
                    charge      * 0.25 +
                    historique  * 0.35 +
                    (1 - dispo) * 0.25 +      # ← indisponibilité = risque
                    quantite    * 0.15
                )
                score = min(max(score, 0.0), 1.0)
                results.append([1 - score, score])
            return np.array(results)

        def predict(self, X: np.ndarray) -> np.ndarray:
            probas = self.predict_proba(X)
            return np.array([1 if p[1] >= 0.5 else 0 for p in probas])

    return SimulationModel()


def charger_modele():
    """Charge le modèle depuis .pkl ou retourne le modèle de simulation."""
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, 'rb') as f:
                return pickle.load(f)
        except Exception:
            pass
    return _get_simulation_model()


def predire_retard(features: dict) -> dict:
    """
    Prend un dictionnaire de features et retourne
    la probabilité de retard sur une échelle 0-100.
    """
    modele = charger_modele()
    X = np.array([list(features.values())])
    probabilite = float(modele.predict_proba(X)[0][1])

    return {
        'probabilite': round(probabilite * 100, 2),
        'en_retard':   bool(modele.predict(X)[0]),
    }