import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import csv
from pathlib import Path

# Reproducibility
np.random.seed(42)

# 1. System and Cost Parameters
NUM_SIMULATIONS = 20000  # Simulation budget
GEN_POWER_KW = 600.0  # Rated power per generator in kW
DIESEL_TANK_L = 12000.0  # Diesel fuel tank capacity in liters
DIESEL_CONSUMPTION_L_KWH = 0.27  # Base fuel consumption at full load (L/kWh)

START_PROBABILITY = 0.96  # Start reliability (Bernoulli distribution)
LAMBDA_RUN_FAIL = 1 / 800.0  # Failure rate during operation (Exponential distribution)
WEIBULL_K = 0.85  # Shape parameter for outage duration
WEIBULL_SCALE = 2.0  # Scale parameter for outage duration in hours

MAINTENANCE_COST_GEN_EUR = 15000.0  # Annual maintenance and inspection cost per generator in EUR
REPAIR_COST_DEFECT_EUR = 8000.0  # Average repair cost per mechanical defect in EUR
OUTAGES_PER_YEAR = 2.0  # Expected grid outages per year

# 2. Parameter Validation
assert NUM_SIMULATIONS > 0, "Number of simulations must be positive."
assert 0.0 <= START_PROBABILITY <= 1.0, "Start probability must be between 0 and 1."
assert GEN_POWER_KW > 0 and DIESEL_TANK_L > 0, "Power rating and tank volume must be positive."
assert LAMBDA_RUN_FAIL > 0 and WEIBULL_K > 0 and WEIBULL_SCALE > 0, "Distribution parameters must be positive."
assert MAINTENANCE_COST_GEN_EUR >= 0 and REPAIR_COST_DEFECT_EUR >= 0, "Cost parameters must be non-negative."


# 3. Simulation
def sample_weibull_from_uniform(u, k, scale):
    """Inverse transform sampling for a Weibull distribution."""
    return scale * (-np.log(1.0 - u)) ** (1.0 / k)


def simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators
):
    """Simulate N grid outages for a given number of emergency power generators."""
    n = len(u_outage)
    failures = np.zeros(n)
    mech_defects = np.zeros(n)

    for i in range(n):
        duration = sample_weibull_from_uniform(
            u_outage[i], WEIBULL_K, WEIBULL_SCALE
        )

        # Approximate daily load profile + random noise
        hour = u_hour[i] * 24.0
        base_load = 750.0 + 250.0 * np.sin((hour - 7.0) * np.pi / 12.0)
        demand_kw = max(400.0, base_load + u_noise[i])

        ok = 0
        defects = 0

        for g in range(num_generators):
            if u_start[i, g] < START_PROBABILITY:
                runtime = -(1.0 / LAMBDA_RUN_FAIL) * np.log(
                    1.0 - u_runtime[i, g]
                )
                if runtime >= duration:
                    ok += 1
                else:
                    defects += 1

        mech_defects[i] = defects
        available_power = ok * GEN_POWER_KW

        if available_power > 0:
            load_factor = min(1.0, max(0.2, demand_kw / available_power))
        else:
            load_factor = 1.0
        # Part-load penalty & stochastic fuel consumption variation (CRN-compatible)
        part_load_penalty = 0.04 * (1.0 - load_factor)
        random_variation = (u_diesel[i] - 0.5) * 0.04
        effective_consumption_rate = (
            DIESEL_CONSUMPTION_L_KWH + part_load_penalty + random_variation
        )
        fuel_needed = demand_kw * duration * effective_consumption_rate

        # Check critical bottlenecks (1 = system failure)
        power_shortage = available_power < demand_kw
        fuel_depletion = fuel_needed > DIESEL_TANK_L

        if power_shortage or fuel_depletion:
            failures[i] = 1.0

    return failures, mech_defects

# 4. COMMON RANDOM NUMBERS (CRN) COMPARISON
u_outage = np.random.uniform(0, 1, NUM_SIMULATIONS)
u_hour = np.random.uniform(0, 1, NUM_SIMULATIONS)
u_noise = np.random.normal(0, 50, NUM_SIMULATIONS)
u_start = np.random.uniform(0, 1, (NUM_SIMULATIONS, 3))
u_runtime = np.random.uniform(0, 1, (NUM_SIMULATIONS, 3))
u_diesel = np.random.uniform(0, 1, NUM_SIMULATIONS)

fails_n, defects_n = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators=2
)
fails_n1, defects_n1 = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators=3
)

diff_crn = fails_n - fails_n1

mean_n = np.mean(fails_n)
se_n = np.std(fails_n, ddof=1) / np.sqrt(NUM_SIMULATIONS)

mean_n1 = np.mean(fails_n1)
se_n1 = np.std(fails_n1, ddof=1) / np.sqrt(NUM_SIMULATIONS)

mean_diff = np.mean(diff_crn)
se_diff_crn = np.std(diff_crn, ddof=1) / np.sqrt(NUM_SIMULATIONS)

print("RESULTS (POINT ESTIMATES & STANDARD ERRORS)")
print(f"Failure probability n   (2 gen.): {mean_n * 100:.2f}% (SE: {se_n * 100:.3f}%)")
print(f"Failure probability n+1 (3 gen.): {mean_n1 * 100:.2f}% (SE: {se_n1 * 100:.3f}%)")
print(f"Risk reduction by n+1 (CRN):      {mean_diff * 100:.2f}% (SE: {se_diff_crn * 100:.3f}%)")

# 5. COST-BENEFIT EVALUATION
cost_n = (2 * MAINTENANCE_COST_GEN_EUR) + (
    np.mean(defects_n) * REPAIR_COST_DEFECT_EUR * OUTAGES_PER_YEAR
)
cost_n1 = (3 * MAINTENANCE_COST_GEN_EUR) + (
    np.mean(defects_n1) * REPAIR_COST_DEFECT_EUR * OUTAGES_PER_YEAR
)

extra_cost = cost_n1 - cost_n
cost_per_pct_point = (
    extra_cost / (mean_diff * 100) if mean_diff > 0 else float("inf")
)

print("\n MAINTENANCE & REPAIR COSTS")
print(f"Expected annual cost System n   (2 gen.): {cost_n:,.2f} EUR")
print(f"Expected annual cost System n+1 (3 gen.): {cost_n1:,.2f} EUR")
print(f"Additional annual cost for 3rd generator: {extra_cost:,.2f} EUR / year")
print(f"Cost per percentage point risk reduction: {cost_per_pct_point:,.2f} EUR")

# 6. BOOTSTRAP CONFIDENCE INTERVAL
B = 2000
boot_diffs = np.empty(B)
for b in range(B):
    idx = np.random.randint(0, NUM_SIMULATIONS, NUM_SIMULATIONS)
    boot_diffs[b] = np.mean(diff_crn[idx])

ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
print("\n BOOTSTRAP 95% CONFIDENCE INTERVAL")
print(f"95% Bootstrap CI for risk reduction: [{ci_low * 100:.2f}%, {ci_high * 100:.2f}%]")
