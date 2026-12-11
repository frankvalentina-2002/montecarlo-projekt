import matplotlib.pyplot as plt
import numpy as np

# Reproduzierbarkeit
np.random.seed(42)

# 1. System- und Kostenparameter
ANZAHL_SIMULATIONEN = 20000  # Simulationsbudget
GENERATOR_LEISTUNG_KW = 600.0  # Leistung pro Generator in kW
DIESEL_TANK_L = 12000.0  # Dieselvorrat im Tank in Litern
DIESEL_VERBRAUCH_L_KWH = 0.27  # Basis-Verbrauch bei Volllast (L/kWh)

START_WAHRSCHEINLICHKEIT = 0.96  # Startwahrscheinlichkeit (Bernoulli-Verteilung)
LAMBDA_RUN_FAIL = 1 / 800.0  # Ausfallrate im Betrieb (Exponential-Verteilung)
WEIBULL_K = 0.85  # Formparameter Ausfalldauer
WEIBULL_SCALE = 2.0  # Skalenparameter Ausfalldauer in Stunden

# Kostenparameter (Zusatzaufgabe)
WARTUNGSKOSTEN_GEN_EUR = 15000.0  # Jährliche Wartungs- & Prüfkosten pro Generator in EUR
REPARATURKOSTEN_DEFEKT_EUR = 8000.0  # Durchschnittliche Reparaturkosten bei Defekt in EUR
NETZAUSFAELLE_PRO_JAHR = 2.0  # Erwartete Netzausfälle pro Jahr

# 2. Parameter-Check
assert ANZAHL_SIMULATIONEN > 0, "Anzahl der Simulationen muss positiv sein."
assert 0.0 <= START_WAHRSCHEINLICHKEIT <= 1.0, "Startwahrscheinlichkeit muss zwischen 0 und 1 liegen."
assert GENERATOR_LEISTUNG_KW > 0 and DIESEL_TANK_L > 0, "Leistung und Tankvolumen müssen positiv sein."
assert LAMBDA_RUN_FAIL > 0 and WEIBULL_K > 0 and WEIBULL_SCALE > 0, "Verteilungsparameter müssen positiv sein."
assert WARTUNGSKOSTEN_GEN_EUR >= 0 and REPARATURKOSTEN_DEFEKT_EUR >= 0, "Kostenparameter müssen nicht-negativ sein."