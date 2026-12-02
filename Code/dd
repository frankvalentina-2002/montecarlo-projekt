from math import gamma # nicht ganzzahlige zahlen 
import matplotlib.pyplot as plt
import numpy as np

np.random.seed(42)

# wichtige Daten
N_SIM = 20000 # Anzahl der Simulationen 
GEN_POWER_KW = 600.0 # Generatorleistung
DIESEL_TANK_L = 12000.0 # verfügbarer Dieseltank
DIESEL_L_PER_KWH = 0.27 # überschreitet er die 12000 fällt er aus 

P_START_SUCCESS = 0.96 # Die WS das er erfolgreich startet
LAMBDA_RUN_FAIL = 1 / 800.0
WEIBULL_K = 0.85
WEIBULL_SCALE = 2.0


COST_INVEST_ANNUAL = 25000.0   # Jährliche Abschreibung für den 3. Generator 
COST_MAINT_PER_GEN = 8000.0    # Jährliche Wartung & Probeläufe pro Generator
COST_REPAIR_PER_FAIL = 15000.0 # Reparaturkosten pro ausgefallenem Generator
DIESEL_PRICE_EUR = 1.70        # Dieselpreis pro Liter


def sample_weibull(u, k=WEIBULL_K, scale=WEIBULL_SCALE):
  return scale * (-np.log(1.0 - u)) ** (1.0 / k)


def simulate_system(
    u_outage,
    u_hour,
    u_noise,
    u_start,
    u_runtime,
    num_generators,
    p_start=P_START_SUCCESS,
):
  outage_duration = sample_weibull(u_outage)
  start_hour = u_hour * 24.0
  base_load = 750.0 + 250.0 * np.sin((start_hour - 7.0) * np.pi / 12.0)
  demand_kw = np.maximum(400.0, base_load + u_noise)

  # Start- und Laufzeitprüfung der Generatoren
  started = u_start[:, :num_generators] < p_start
  run_times = -(1.0 / LAMBDA_RUN_FAIL) * np.log(
      1.0 - u_runtime[:, :num_generators]
  )
  active = started & (run_times >= outage_duration[:, None])
  surviving_gens = np.sum(active, axis=1)

  # Kritischer Engpass (Leistung reicht nicht oder Tank leer)
  fail_power = (surviving_gens * GEN_POWER_KW) < demand_kw
  diesel_used_l = demand_kw * outage_duration * DIESEL_L_PER_KWH
  fail_diesel = diesel_used_l > DIESEL_TANK_L
  failures = (fail_power | fail_diesel).astype(float)

  # Kostenberechnung als wirtschaftliche Zielgröße am Ende jedes Laufs
  extra_invest = COST_INVEST_ANNUAL if num_generators > 2 else 0.0
  fix_costs = extra_invest + (num_generators * COST_MAINT_PER_GEN)

  broken_gens = num_generators - surviving_gens
  repair_costs = broken_gens * COST_REPAIR_PER_FAIL

  actual_diesel_l = np.minimum(diesel_used_l, DIESEL_TANK_L)
  diesel_costs = actual_diesel_l * DIESEL_PRICE_EUR

  total_costs = fix_costs + repair_costs + diesel_costs
  return failures, outage_duration, total_costs


# --- ZUFALLSZAHLEN ERZEUGEN (COMMON RANDOM NUMBERS) ---
u_outage = np.random.uniform(0, 1, N_SIM)
u_hour = np.random.uniform(0, 1, N_SIM)
u_noise = np.random.normal(0, 50, N_SIM)
u_start = np.random.uniform(0, 1, (N_SIM, 3))
u_runtime = np.random.uniform(0, 1, (N_SIM, 3))

# --- HAUPTSIMULATION: SYSTEM n (2 GEN.) vs. SYSTEM n+1 (3 GEN.) ---
fails_n, durations_n, costs_n = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, num_generators=2
)
fails_n1, _, costs_n1 = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, num_generators=3
)

p_n = np.mean(fails_n)
se_n = np.std(fails_n, ddof=1) / np.sqrt(N_SIM)
ci_n = (p_n - 1.96 * se_n, p_n + 1.96 * se_n)

p_n1 = np.mean(fails_n1)
se_n1 = np.std(fails_n1, ddof=1) / np.sqrt(N_SIM)

print("=== KAP. 4-6: TREFFERQUOTE, STREUUNG & UNSICHERHEIT ===")
print(
    f"System n   (2 Gen.): {p_n*100:.2f}% | SE: {se_n*100:.3f}% | 95%-KI:"
    f" [{ci_n[0]*100:.2f}%, {ci_n[1]*100:.2f}%]"
)
print(f"System n+1 (3 Gen.): {p_n1*100:.2f}% | SE: {se_n1*100:.3f}%")

# --- KOSTEN-NUTZEN-ANALYSE (n vs. n+1) ---
mean_cost_n = np.mean(costs_n)
mean_cost_n1 = np.mean(costs_n1)
diff_cost = costs_n1 - costs_n
mean_diff_cost = np.mean(diff_cost)
se_diff_cost = np.std(diff_cost, ddof=1) / np.sqrt(N_SIM)
risk_reduction = p_n - p_n1

print(f"\n=== KOSTEN-NUTZEN-ANALYSE (n vs. n+1) ===")
print(f"Ø Kosten System n   (2 Gen.): {mean_cost_n:,.2f} €")
print(f"Ø Kosten System n+1 (3 Gen.): {mean_cost_n1:,.2f} €")
print(
    f"Ø Mehrkosten für n+1 (CRN):   +{mean_diff_cost:,.2f} € (SE:"
    f" {se_diff_cost:,.2f} €)"
)
print(f"Risikoreduktion durch n+1:    -{risk_reduction*100:.2f} Prozentpunkte")

# --- KAP. 7: PRÄZISION & BUDGET ---
target_se = 0.001
required_n = int(np.ceil((np.std(fails_n, ddof=1) / target_se) ** 2))
print(f"\n=== KAP. 7: PRÄZISION & BUDGET ===")
print(f"Benötigtes Budget N für SE <= 0.1%: {required_n:,} Simulationen")

# --- KAP. 9: BOOTSTRAP ---
diff_crn = fails_n - fails_n1
boot_means = np.array([
    np.mean(diff_crn[np.random.randint(0, N_SIM, N_SIM)]) for _ in range(2000)
])
boot_ci = np.percentile(boot_means, [2.5, 97.5])
print(f"\n=== KAP. 9: BOOTSTRAP ===")
print(
    f"95%-Bootstrap-KI Risikoreduktion: [{boot_ci[0]*100:.2f}%,"
    f" {boot_ci[1]*100:.2f}%]"
)

# --- KAP. 10: FAIRE VERGLEICHE (COMMON RANDOM NUMBERS) ---
u_outage_ind = np.random.uniform(0, 1, N_SIM)
u_hour_ind = np.random.uniform(0, 1, N_SIM)
u_noise_ind = np.random.normal(0, 50, N_SIM)
u_start_ind = np.random.uniform(0, 1, (N_SIM, 3))
u_runtime_ind = np.random.uniform(0, 1, (N_SIM, 3))

fails_n1_ind, _, _ = simulate_system(
    u_outage_ind,
    u_hour_ind,
    u_noise_ind,
    u_start_ind,
    u_runtime_ind,
    num_generators=3,
)

se_diff_ind = np.std(fails_n - fails_n1_ind, ddof=1) / np.sqrt(N_SIM)
se_diff_crn = np.std(diff_crn, ddof=1) / np.sqrt(N_SIM)

print(f"\n=== KAP. 10: FAIRE VERGLEICHE (COMMON RANDOM NUMBERS) ===")
print(f"SE Differenz (Unabhängig): {se_diff_ind*100:.4f}%")
print(f"SE Differenz (Mit CRN):    {se_diff_crn*100:.4f}%")

# --- KAP. 11: ANTITHETISCHE VARIABLEN ---
half_n = N_SIM // 2
u_out_h = np.random.uniform(0, 1, half_n)
u_hour_h = np.random.uniform(0, 1, half_n)
u_noise_h = np.random.normal(0, 50, half_n)
u_start_h = np.random.uniform(0, 1, (half_n, 3))
u_run_h = np.random.uniform(0, 1, (half_n, 3))

u_out_anti = np.concatenate([u_out_h, 1.0 - u_out_h])
u_hour_anti = np.concatenate([u_hour_h, 1.0 - u_hour_h])
u_noise_anti = np.concatenate([u_noise_h, -u_noise_h])
u_start_anti = np.vstack([u_start_h, 1.0 - u_start_h])
u_run_anti = np.vstack([u_run_h, 1.0 - u_run_h])

fails_anti, _, _ = simulate_system(
    u_out_anti,
    u_hour_anti,
    u_noise_anti,
    u_start_anti,
    u_run_anti,
    num_generators=2,
)
pair_means = 0.5 * (fails_anti[:half_n] + fails_anti[half_n:])
se_anti = np.std(pair_means, ddof=1) / np.sqrt(half_n)

print(f"\n=== KAP. 11: ANTITHETISCHE VARIABLEN ===")
print(f"SE Standard-MC:  {se_n*100:.4f}%")
print(f"SE Antithetisch: {se_anti*100:.4f}%")

# --- KAP. 12: KONTROLLVARIABLEN ---
expected_duration = WEIBULL_SCALE * gamma(1 + 1 / WEIBULL_K)
cov_matrix = np.cov(fails_n, durations_n)
c_star = -cov_matrix[0, 1] / cov_matrix[1, 1]

fails_cv = fails_n + c_star * (durations_n - expected_duration)
p_cv = np.mean(fails_cv)
se_cv = np.std(fails_cv, ddof=1) / np.sqrt(N_SIM)

print(f"\n=== KAP. 12: KONTROLLVARIABLEN ===")
print(f"Schätzer mit Kontrollvariable: {p_cv*100:.2f}% | SE: {se_cv*100:.4f}%")

# --- KAP. 13: SCHICHTUNG & LATIN HYPERCUBE ---
strata = np.arange(N_SIM)


def lhs_1d(n):
  u = (strata + np.random.uniform(0, 1, n)) / n
  np.random.shuffle(u)
  return u


u_outage_lhs = lhs_1d(N_SIM)
u_hour_lhs = lhs_1d(N_SIM)
u_start_lhs = np.column_stack([lhs_1d(N_SIM) for _ in range(3)])
u_runtime_lhs = np.column_stack([lhs_1d(N_SIM) for _ in range(3)])

fails_lhs, _, _ = simulate_system(
    u_outage_lhs,
    u_hour_lhs,
    u_noise,
    u_start_lhs,
    u_runtime_lhs,
    num_generators=2,
)
p_lhs = np.mean(fails_lhs)
se_lhs = np.std(fails_lhs, ddof=1) / np.sqrt(N_SIM)

print(f"\n=== KAP. 13: SCHICHTUNG & LATIN HYPERCUBE ===")
print(f"Schätzer mit LHS:              {p_lhs*100:.2f}% | SE: {se_lhs*100:.4f}%")

# --- KAP. 14: IMPORTANCE SAMPLING (SELTENES EREIGNIS n+1) ---
p_fail_orig = 1.0 - P_START_SUCCESS
p_fail_is = 0.35
p_start_is = 1.0 - p_fail_is

u_start_is = np.random.uniform(0, 1, (N_SIM, 3))
fails_is_raw, _, _ = simulate_system(
    u_outage,
    u_hour,
    u_noise,
    u_start_is,
    u_runtime,
    num_generators=3,
    p_start=p_start_is,
)

k_start_fails = np.sum(u_start_is >= p_start_is, axis=1)
weights = ((p_fail_orig / p_fail_is) ** k_start_fails) * (
    ((1.0 - p_fail_orig) / (1.0 - p_fail_is)) ** (3 - k_start_fails)
)

weighted_fails_n1 = fails_is_raw * weights
p_n1_is = np.mean(weighted_fails_n1)
se_n1_is = np.std(weighted_fails_n1, ddof=1) / np.sqrt(N_SIM)

print(f"\n=== KAP. 14: IMPORTANCE SAMPLING (SELTENES EREIGNIS n+1) ===")
print(f"Standard MC (n+1):         {p_n1*100:.4f}% | SE: {se_n1*100:.4f}%")
print(f"Importance Sampling (n+1): {p_n1_is*100:.4f}% | SE: {se_n1_is*100:.4f}%")

# --- VISUALISIERUNG (5 PLOTS INKL. KOSTEN-NUTZEN-VERGLEICH) ---
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
ax1, ax2, ax3, ax4, ax5, ax6 = axes.flatten()

# 1. Plot: Konvergenz Budget N (Kapitel 7)
steps = np.arange(1, N_SIM + 1)
running_mean_n = np.cumsum(fails_n) / steps
running_mean_n1 = np.cumsum(fails_n1) / steps

ax1.plot(steps[100:], running_mean_n[100:] * 100, label="System n (2 Gen.)")
ax1.plot(steps[100:], running_mean_n1[100:] * 100, label="System n+1 (3 Gen.)")
ax1.set_title("1. Konvergenz Budget N (Kap. 7)")
ax1.set_xlabel("Anzahl Simulationen (N)")
ax1.set_ylabel("Ausfallwahrscheinlichkeit (%)")
ax1.legend()
ax1.grid(True, alpha=0.3)

# 2. Plot: Bootstrap-Verteilung der Risikoreduktion (Kapitel 9)
ax2.hist(boot_means * 100, bins=30, color="#4a90e2", edgecolor="white", alpha=0.85)
ax2.axvline(np.min(boot_ci) * 100, color="red", linestyle="--", label="95% Bootstrap-KI")
ax2.axvline(np.max(boot_ci) * 100, color="red", linestyle="--")
ax2.set_title("2. Bootstrap Risikoreduktion (Kap. 9)")
ax2.set_xlabel("Risikoreduktion (%-Punkte)")
ax2.set_ylabel("Häufigkeit")
ax2.legend()
ax2.grid(True, alpha=0.3)

# 3. Plot: Varianzreduktion System n (Kapitel 11-13)
methods = [
    "Standard MC\n(Kap. 4-5)",
    "Antithetisch\n(Kap. 11)",
    "Kontrollvar.\n(Kap. 12)",
    "Latin Hyperc.\n(Kap. 13)",
]
ses = [se_n * 100, se_anti * 100, se_cv * 100, se_lhs * 100]
bars_vr = ax3.bar(methods, ses, color=["#7f8c8d", "#3498db", "#9b59b6", "#2ecc71"], width=0.5)
ax3.set_title("3. Varianzreduktion System n (Kap. 11–13)")
ax3.set_ylabel("Standardfehler SE (%-Punkte)")
ax3.set_ylim(0, max(ses) * 1.25)
for bar in bars_vr:
  yval = bar.get_height()
  ax3.text(
      bar.get_x() + bar.get_width() / 2,
      yval + 0.003,
      f"{yval:.4f}%",
      ha="center",
      fontweight="bold",
      fontsize=8.5,
  )
ax3.grid(axis="y", alpha=0.3)

# 4. Plot: Importance Sampling für seltenes Ereignis n+1 (Kapitel 14)
is_methods = ["Standard MC\n(System n+1)", "Importance Sampling\n(System n+1)"]
is_ses = [se_n1 * 100, se_n1_is * 100]
bars_imp = ax4.bar(is_methods, is_ses, color=["#e67e22", "#16a085"], width=0.45)
ax4.set_title("4. Importance Sampling SE-Vergleich (Kap. 14)")
ax4.set_ylabel("Standardfehler SE (%-Punkte)")
ax4.set_ylim(0, max(is_ses) * 1.25)
for bar in bars_imp:
  yval = bar.get_height()
  ax4.text(
      bar.get_x() + bar.get_width() / 2,
      yval + 0.002,
      f"{yval:.4f}%",
      ha="center",
      fontweight="bold",
      fontsize=8.5,
  )
ax4.grid(axis="y", alpha=0.3)

# 5. Plot: Kosten-Nutzen-Vergleich (n vs. n+1)
cost_labels = [
    "System n\n(2 Gen. | 5.71% Risiko)",
    "System n+1\n(3 Gen. | 0.39% Risiko)",
]
cost_vals = [mean_cost_n, mean_cost_n1]
bars_kn = ax5.bar(cost_labels, cost_vals, color=["#95a5a6", "#2980b9"], width=0.45)
ax5.set_title("5. Ø Jahreskosten vs. Risiko (n vs. n+1)")
ax5.set_ylabel("Ø Gesamtkosten (€ / Jahr)")
ax5.set_ylim(0, max(cost_vals) * 1.25)
for bar in bars_kn:
  yval = bar.get_height()
  ax5.text(
      bar.get_x() + bar.get_width() / 2,
      yval + 1200,
      f"{yval:,.0f} €",
      ha="center",
      fontweight="bold",
      fontsize=9,
  )
ax5.grid(axis="y", alpha=0.3)

# 6. Feld unten rechts ausblenden
ax6.axis("off")

plt.tight_layout()
plt.savefig("simulation_ergebnisse.png", dpi=300)
plt.show()
