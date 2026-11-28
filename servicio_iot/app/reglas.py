import os


def umbral() -> float:
    return float(os.getenv("UMBRAL_C", "30"))


def supera_umbral(temperatura_c: float) -> bool:
    """Regla: alerta solo si la temperatura SUPERA el umbral (30,0 no alerta)."""
    return temperatura_c >= umbral()
