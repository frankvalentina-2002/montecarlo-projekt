import matplotlib.pyplot as plt
import numpy as np

# Reproduzierbarkeit sicherstellen ....
np.random.seed(42)

# ==========================================
# 1. SYSTEM- & KOSTENPARAMETER
# ==========================================
N_SIM = 20000  # Simulationsbudget (Kap. 7)
GEN_POWER_KW = 600.0  # Leistung pro Generator in kW
DIESEL_TANK_L = 12000.0  # Dieselvorrat im Tank in Litern
DIESEL_BASE_L_PER_KWH = 0.27  # Basis-Verbrauch bei Volllast (L/kWh)

P_START_SUCCESS = 0.96  # Startwahrscheinlichkeit (Bernoulli)
LAMBDA_RUN_FAIL = 1 / 800.0  # Ausfallrate im Betrieb (Exponential)
WEIBULL_K = 0.85  # Formparameter Ausfalldauer
WEIBULL_SCALE = 2.0  # Skalenparameter Ausfalldauer (Stunden)

