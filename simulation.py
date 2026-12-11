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

<<<<<<< HEAD
P_START_SUCCESS = 0.96  # Startwahrscheinlichkeit (Bernoulli)
LAMBDA_RUN_FAIL = 1 / 800.0  # Ausfallrate im Betrieb (Exponential)
WEIBULL_K = 0.85  # Formparameter Ausfalldauer
WEIBULL_SCALE = 2.0  # Skalenparameter Ausfalldauer (Stunden)

# Deterministische Kostenparameter für die End-Auswertung (E-Mail-Idee)
COST_MAINTENANCE_PER_GEN = (
    15000.0  # Jährliche Wartungs- & Prüfkosten pro Generator (€)
)
COST_REPAIR_PER_DEFECT = (
    8000.0  # Durchschnittliche Reparaturkosten bei Defekt (€)
)
OUTAGES_PER_YEAR = 2.0  # Erwartete Netzausfälle pro Jahr


# ==========================================
# 2. INVERSE TRANSFORMATIONS-FUNKTION
# ==========================================
def sample_weibull_from_uniform(u, k, scale):
    """Wandelt Uniform-Zufallszahlen [0,1) in Weibull-verteilte Ausfalldauern um.

    Ermöglicht Common Random Numbers (CRN) und Antithetische Variablen.
    """
    return scale * (-np.log(1.0 - u)) ** (1.0 / k)


# ==========================================
# 3. KERN-SIMULATIONSLOGIK (EIGENE LOGIK)
# ==========================================
def simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators
):
    """Simuliert N Durchläufe für ein System mit vorgegebenen Uniform-Zufallszahlen."""
    n = len(u_outage)
    failures = np.zeros(n)
    mech_defects = np.zeros(n)

    # Jeden Durchlauf einzeln und nachvollziehbar prüfen
    for i in range(n):
        # A) Stromausfalldauer (Weibull-verteilt)
        dauer = sample_weibull_from_uniform(
            u_outage[i], WEIBULL_K, WEIBULL_SCALE
        )

        # B) Krankenhaus-Strombedarf (Tagesverlauf + Normalverteilungs-Rauschen)
        stunde = u_hour[i] * 24.0
        basis_last = 750.0 + 250.0 * np.sin((stunde - 7.0) * np.pi / 12.0)
        bedarf_kw = max(400.0, basis_last + u_noise[i])

        # C) Einzelne Generatoren auf Start und Laufzeit prüfen
        funktionierende_gens = 0
        defekte_in_durchlauf = 0

        for g in range(num_generators):
            # Springt Generator g an? (Bernoulli)
            if u_start[i, g] < P_START_SUCCESS:
                # Laufzeit bis zum mechanischen Defekt (Exponentialverteilung)
                laufzeit = -(1.0 / LAMBDA_RUN_FAIL) * np.log(
                    1.0 - u_runtime[i, g]
                )

                if laufzeit >= dauer:
                    funktionierende_gens += 1
                else:
                    # Generator ist angesprungen, aber während des Ausfalls kaputtgegangen
                    defekte_in_durchlauf += 1

        mech_defects[i] = defekte_in_durchlauf
        verfuegbare_leistung = funktionierende_gens * GEN_POWER_KW

        # D) EIGENE ERWEITERUNG 1: Auslastungsabhängiger & stochastischer Dieselverbrauch
        if verfuegbare_leistung > 0:
            # Auslastung zwischen 20% und 100% begrenzen
            auslastung = min(1.0, max(0.2, bedarf_kw / verfuegbare_leistung))
        else:
            auslastung = 1.0

        # Teillast-Zuschlag: Bei geringer Auslastung arbeitet der Motor ineffizienter
        teillast_zuschlag = 0.04 * (1.0 - auslastung)

        # Zufällige Verbrauchsschwankung (+/- 0.02 L/kWh) über u_diesel (CRN-fähig!)
        zufalls_schwankung = (u_diesel[i] - 0.5) * 0.04

        aktueller_verbrauch_rate = (
            DIESEL_BASE_L_PER_KWH + teillast_zuschlag + zufalls_schwankung
        )
        benoetigter_diesel = bedarf_kw * dauer * aktueller_verbrauch_rate

        # E) Kritische Engpässe prüfen (1 = Systemausfall)
        leistungs_ausfall = verfuegbare_leistung < bedarf_kw
        diesel_ausfall = benoetigter_diesel > DIESEL_TANK_L

        if leistungs_ausfall or diesel_ausfall:
            failures[i] = 1.0

    return failures, mech_defects


# ==========================================
# 4. KAPITEL 10: FAIRE VERGLEICHE (CRN)
# ==========================================
# Gemeinsame Zufallszahlen für System n (2 Gen.) und System n+1 (3 Gen.)
u_outage = np.random.uniform(0, 1, N_SIM)
u_hour = np.random.uniform(0, 1, N_SIM)
u_noise = np.random.normal(0, 50, N_SIM)
u_start = np.random.uniform(0, 1, (N_SIM, 3))
u_runtime = np.random.uniform(0, 1, (N_SIM, 3))
u_diesel = np.random.uniform(0, 1, N_SIM)

fails_n, defects_n = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators=2
)
fails_n1, defects_n1 = simulate_system(
    u_outage, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators=3
)

# Differenz für Risikoreduktion
diff_crn = fails_n - fails_n1

# Kapitel 4 & 5: Schätzer & Standardfehler
mean_n = np.mean(fails_n)
se_n = np.std(fails_n, ddof=1) / np.sqrt(N_SIM)

mean_n1 = np.mean(fails_n1)
se_n1 = np.std(fails_n1, ddof=1) / np.sqrt(N_SIM)

mean_diff = np.mean(diff_crn)
se_diff_crn = np.std(diff_crn, ddof=1) / np.sqrt(N_SIM)

print("--- ERGEBNISSE (KAP. 4, 5 & 10) ---")
print(
    f"Ausfallwahrscheinlichkeit n   (2 Gen.): {mean_n*100:.2f}% (SE: {se_n*100:.3f}%)"
)
print(
    f"Ausfallwahrscheinlichkeit n+1 (3 Gen.): {mean_n1*100:.2f}% (SE: {se_n1*100:.3f}%)"
)
print(
    f"Risikoreduktion durch n+1 (CRN):        {mean_diff*100:.2f}% (SE: {se_diff_crn*100:.3f}%)"
)


# ==========================================
# 5. EIGENE ERWEITERUNG 2: KOSTEN-NUTZEN-AUSWERTUNG
# ==========================================
kosten_n = (2 * COST_MAINTENANCE_PER_GEN) + (
    np.mean(defects_n) * COST_REPAIR_PER_DEFECT * OUTAGES_PER_YEAR
)
kosten_n1 = (3 * COST_MAINTENANCE_PER_GEN) + (
    np.mean(defects_n1) * COST_REPAIR_PER_DEFECT * OUTAGES_PER_YEAR
)

mehrkosten = kosten_n1 - kosten_n
kosten_pro_prozentpunkt = (
    mehrkosten / (mean_diff * 100) if mean_diff > 0 else float("inf")
)

print("\n--- WARTUNGS- & REPARATURKOSTEN (AUSWERTUNG) ---")
print(f"Erwartete Kosten/Jahr System n   (2 Gen.): {kosten_n:,.2f} €")
print(f"Erwartete Kosten/Jahr System n+1 (3 Gen.): {kosten_n1:,.2f} €")
print(f"Mehrkosten für 3. Generator:               {mehrkosten:,.2f} € / Jahr")
print(
    f"Kosten pro gewonnenem %-Punkt Sicherheit:  {kosten_pro_prozentpunkt:,.2f} €"
)


# ==========================================
# 6. KAPITEL 9: BOOTSTRAP-KONFIDENZINTERVALL
# ==========================================
B = 2000
boot_diffs = np.empty(B)
for b in range(B):
    idx = np.random.randint(0, N_SIM, N_SIM)
    boot_diffs[b] = np.mean(diff_crn[idx])

ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])
print("\n--- BOOTSTRAP (KAP. 9) ---")
print(
    f"95%-Bootstrap-KI für Risikoreduktion:   [{ci_low*100:.2f}%, {ci_high*100:.2f}%]"
)


# ==========================================
# 7. KAPITEL 11: ANTITHETISCHE VARIABLEN
# ==========================================
half_n = N_SIM // 2
u_half = np.random.uniform(0, 1, half_n)
u_anti = np.concatenate(
    [u_half, 1.0 - u_half]
)  # Antithetische Paare (U und 1-U)

fails_n_anti, _ = simulate_system(
    u_anti, u_hour, u_noise, u_start, u_runtime, u_diesel, num_generators=2
)
pair_means = 0.5 * (fails_n_anti[:half_n] + fails_n_anti[half_n:])
se_anti = np.std(pair_means, ddof=1) / np.sqrt(half_n)

print("\n--- VARIANZREDUKTION (KAP. 11) ---")
print(f"Standardfehler Standard-MC (System n):  {se_n*100:.4f}%")
print(f"Standardfehler Antithetisch (System n): {se_anti*100:.4f}%")


# ==========================================
# 8. PLOTS (KAP. 4, 7 & 9)
# ==========================================
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

# Plot 1: Konvergenz über das Simulationsbudget N (Kapitel 7)
steps = np.arange(1, N_SIM + 1)
running_mean_n = np.cumsum(fails_n) / steps
running_mean_n1 = np.cumsum(fails_n1) / steps

axes[0].plot(steps[100:], running_mean_n[100:] * 100, label="System n (2 Gen.)")
axes[0].plot(
    steps[100:], running_mean_n1[100:] * 100, label="System n+1 (3 Gen.)"
)
axes[0].set_title("Konvergenz über Simulationsbudget N (Kap. 7)")
axes[0].set_xlabel("Anzahl Simulationen (N)")
axes[0].set_ylabel("Ausfallwahrscheinlichkeit (%)")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# Plot 2: Bootstrap-Verteilung der Risikoreduktion (Kapitel 9)
axes[1].hist(
    boot_diffs * 100, bins=30, color="#4a90e2", edgecolor="white", alpha=0.85
)
axes[1].axvline(
    ci_low * 100, color="red", linestyle="--", label="95% Bootstrap-KI"
)
axes[1].axvline(ci_high * 100, color="red", linestyle="--")
axes[1].set_title("Bootstrap-Verteilung Risikoreduktion (Kap. 9)")
axes[1].set_xlabel("Reduktion der Ausfallwahrscheinlichkeit (%-Punkte)")
axes[1].set_ylabel("Häufigkeit")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()
=======
P_START_SUCCESS = 0.96
LAMBDA_RUN_FAIL = 1 / 800.0
WEIBULL_K = 0.85
WEIBULL_SCALE = 2.0                 #ich bin da
>>>>>>> ce00d3cdeedf097bb888ec12c4b1753f795eb21c
