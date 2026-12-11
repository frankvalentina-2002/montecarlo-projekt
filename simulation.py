"""Monte-Carlo-Simulation für die Projektarbeit."""

from math import gamma
import matplotlib.pyplot as plt
import numpy as np

np.random.seed(42)

# 1.TECHNIK-PARAMETER
N_SIM = 20000
GEN_POWER_KW = 600.0
DIESEL_TANK_L = 12000.0
DIESEL_L_PER_KWH = 0.27

P_START_SUCCESS = 0.96
LAMBDA_RUN_FAIL = 1 / 800.0
WEIBULL_K = 0.85
WEIBULL_SCALE = 2.0                 #ich bin da
