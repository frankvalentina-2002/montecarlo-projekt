import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Reproducibility
np.random.seed(42)

# 1. System and Cost Parameters
NUM_SIMULATIONS = 20000
GEN_POWER_KW = 600.0
DIESEL_TANK_L = 12000.0
DIESEL_CONSUMPTION_L_KWH = 0.27

START_PROBABILITY = 0.96
LAMBDA_RUN_FAIL = 1 / 800.0
WEIBULL_K = 0.85
WEIBULL_SCALE = 2.0

MAINTENANCE_COST_GEN_EUR = 15000.0
REPAIR_COST_DEFECT_EUR = 8000.0
OUTAGES_PER_YEAR = 2.0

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

print("\nMAINTENANCE & REPAIR COSTS")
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
print("\nBOOTSTRAP 95% CONFIDENCE INTERVAL")
print(f"95% Bootstrap CI for risk reduction: [{ci_low * 100:.2f}%, {ci_high * 100:.2f}%]")

# 7. VARIANCE REDUCTION: ANTITHETIC VARIATES
half_n = NUM_SIMULATIONS // 2

u_outage_h = np.random.uniform(0, 1, half_n)
u_hour_h = np.random.uniform(0, 1, half_n)
u_noise_h = np.random.normal(0, 50, half_n)
u_start_h = np.random.uniform(0, 1, (half_n, 3))
u_runtime_h = np.random.uniform(0, 1, (half_n, 3))
u_diesel_h = np.random.uniform(0, 1, half_n)

u_outage_anti = np.concatenate([u_outage_h, 1.0 - u_outage_h])
u_hour_anti = np.concatenate([u_hour_h, 1.0 - u_hour_h])
u_noise_anti = np.concatenate([u_noise_h, -u_noise_h])
u_start_anti = np.concatenate([u_start_h, 1.0 - u_start_h], axis=0)
u_runtime_anti = np.concatenate([u_runtime_h, 1.0 - u_runtime_h], axis=0)
u_diesel_anti = np.concatenate([u_diesel_h, 1.0 - u_diesel_h])

fails_n_anti, _ = simulate_system(
    u_outage_anti,
    u_hour_anti,
    u_noise_anti,
    u_start_anti,
    u_runtime_anti,
    u_diesel_anti,
    num_generators=2,
)
pair_means = 0.5 * (fails_n_anti[:half_n] + fails_n_anti[half_n:])
se_anti = np.std(pair_means, ddof=1) / np.sqrt(half_n)

print("\n--- VARIANCE REDUCTION (ANTITHETIC VARIATES) ---")
print(f"Standard error Standard MC (System n):  {se_n * 100:.4f}%")
print(f"Standard error Antithetic  (System n):  {se_anti * 100:.4f}%")

# 8. SAVE CSV TO REPORTS
root_dir = Path(__file__).resolve().parents[1]
reports_dir = root_dir / "reports"
figures_dir = reports_dir / "figures"
reports_dir.mkdir(parents=True, exist_ok=True)
figures_dir.mkdir(parents=True, exist_ok=True)

with open(reports_dir / "results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["system", "num_generators", "failure_prob", "standard_error", "annual_cost_eur"])
    writer.writerow(["System n", 2, round(mean_n, 6), round(se_n, 6), round(cost_n, 2)])
    writer.writerow(["System n+1", 3, round(mean_n1, 6), round(se_n1, 6), round(cost_n1, 2)])
# 9. CREATE & SAVE SUMMARY FIGURE (Modern & Clean, No Red/Green)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.8,
})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
fig.patch.set_facecolor("white")

# Palette: Slate, Royal Blue, Indigo/Violet (zero red or green)
COLOR_BASE = "#64748b"      # Slate gray for baseline (System n)
COLOR_IMPROVED = "#2563eb"  # Royal blue for upgraded system (System n+1)
COLOR_HIST = "#93c5fd"      # Soft sky blue for histogram bars
COLOR_ACCENT = "#4f46e5"    # Deep indigo for mean/CI lines
COLOR_TEXT = "#1e293b"      # Dark slate for crisp text

# --- Plot 1: Failure Probability Comparison (n vs. n+1) ---
systems = ["System n\n(2 Generators)", "System n+1\n(3 Generators)"]
probs = [mean_n * 100, mean_n1 * 100]
errors = [se_n * 100, se_n1 * 100]
colors = [COLOR_BASE, COLOR_IMPROVED]

bars = ax1.bar(
    systems,
    probs,
    yerr=errors,
    capsize=4,
    color=colors,
    width=0.45,
    edgecolor="none",
    error_kw={"ecolor": COLOR_TEXT, "elinewidth": 1.2, "capthick": 1.2},
    zorder=3,
)

ax1.set_ylabel("Failure Probability (%)", fontsize=10, color=COLOR_TEXT, labelpad=8)
ax1.set_title("Hospital Power Outage Risk (n vs. n+1)", fontsize=11.5, fontweight="bold", color=COLOR_TEXT, pad=32)
ax1.set_ylim(0, max(probs) * 1.32)
ax1.grid(axis="y", linestyle="-", color="#e2e8f0", zorder=0)

for bar, prob, err, cost in zip(bars, probs, errors, [cost_n, cost_n1]):
    ax1.text(
        bar.get_x() + bar.get_width() / 2,
        prob + err + (max(probs) * 0.04),
        f"{prob:.2f}%\n({cost:,.0f} EUR/yr)",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
        color=COLOR_TEXT,
    )

# --- Plot 2: Bootstrap Distribution of Risk Reduction ---
counts, _, _ = ax2.hist(
    boot_diffs * 100,
    bins=28,
    color=COLOR_HIST,
    edgecolor="white",
    linewidth=0.7,
    alpha=0.9,
    zorder=3,
)

ax2.axvline(
    mean_diff * 100,
    color=COLOR_IMPROVED,
    linestyle="-",
    linewidth=2.2,
    zorder=4,
    label=f"Mean: {mean_diff * 100:.2f}%",
)
ax2.axvline(
    ci_low * 100,
    color=COLOR_ACCENT,
    linestyle="--",
    linewidth=1.6,
    zorder=4,
    label=f"95% CI: [{ci_low * 100:.2f}%, {ci_high * 100:.2f}%]",
)
ax2.axvline(
    ci_high * 100,
    color=COLOR_ACCENT,
    linestyle="--",
    linewidth=1.6,
    zorder=4,
)

# Subtle shaded band for the 95% confidence interval
ax2.axvspan(ci_low * 100, ci_high * 100, color=COLOR_ACCENT, alpha=0.07, zorder=2)

# Add headroom at the top so bars and vertical lines do not touch the upper border
ax2.set_ylim(0, max(counts) * 1.12)

ax2.set_xlabel("Risk Reduction (Percentage Points)", fontsize=10, color=COLOR_TEXT, labelpad=8)
ax2.set_ylabel("Bootstrap Frequency (B = 2,000)", fontsize=10, color=COLOR_TEXT, labelpad=8)
ax2.set_title("Bootstrap 95% Confidence Interval (CRN)", fontsize=11.5, fontweight="bold", color=COLOR_TEXT, pad=32)

# Place legend completely outside above the plot area
ax2.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.02),
    ncol=2,
    frameon=False,
    fontsize=9,
    labelcolor=COLOR_TEXT,
    columnspacing=1.2,
)
ax2.grid(axis="y", linestyle="-", color="#e2e8f0", zorder=0)

# Clean up spines and ticks for both plots
for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=COLOR_TEXT, labelsize=9.5)

plt.tight_layout(pad=2.0)
plt.savefig(figures_dir / "simulation_results.png", dpi=300, bbox_inches="tight")
plt.close(fig)
