# Monte Carlo Simulation: Emergency Power System

## 1. Research Question
What is the optimal number of emergency power generators (600 kW each) for a hospital to minimize total expected costs and outage risks given failure probabilities and fuel consumption?

## 2. Reproduction
* **Python Version:** Python 3.12+ (or 3.14)
* **Commands from an empty folder to the final results:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest test -q
.venv/bin/python src/simulation.py
```

## 3. Expected Results
* **Seed:** `42`
* **Sample Size / Replications:** `N = 20,000`
* **Output Location:** Results and figures are saved automatically in `reports/` (`results.csv` and `reports/figures/`).
* **Point Estimates & Standard Errors:**
  * **System $n$ (2 Generators):** Failure probability `5.71%` (`SE = 0.164%`), expected annual cost `30,076.00 EUR`
  * **System $n+1$ (3 Generators):** Failure probability `0.33%` (`SE = 0.040%`), expected annual cost `45,123.20 EUR`
  * **Risk Reduction by 3rd Generator (CRN):** `5.38` percentage points (`SE = 0.160%`), additional cost `15,047.20 EUR/year` (`2,794.28 EUR` per percentage point)
* **95% Bootstrap Confidence Interval (Risk Reduction, $B = 2{,}000$):** `[5.07%, 5.71%]`
* **Variance Reduction (Antithetic Variates, System $n$):** `SE = 0.1637%` (vs. `0.1641%` Standard MC)

## 4. Model Assumptions and Limitations
* **Parameters:** Generator capacity 600 kW, diesel tank volume 12,000 L, full-load fuel consumption 0.27 L/kWh, annual maintenance 15,000 EUR/generator, repair cost 8,000 EUR/defect, expected grid outages 2.0/year.
* **Distributions:** Start reliability Bernoulli ($p = 0.96$), runtime to failure Exponential ($\lambda = 1/800$), outage duration Weibull ($k = 0.85$, $\text{scale} = 2.0$).
* **Limitations:** Simplified sinusoidal daily load profile with random noise; no refueling during an ongoing power outage.

## 5. Project Structure

* `data/`: Not used (all input data is generated synthetically via Monte Carlo simulation)
* `reports/`: Generated result tables and figures (`reports/figures/`)
* `src/`: Simulation source code (`src/simulation.py`)
* `test/`: Automated reproducibility tests (`test/test_simulation.py`)
* `requirements.txt`: Required Python packages (`numpy`, `matplotlib`, `pytest`)
* `README.md`: Project documentation and reproduction guide

## 6. Sources
### Methodological Literature (Simulation & Statistics)
* **Law, A. M. (2015).** *Simulation Modeling and Analysis* (5th ed.). McGraw-Hill Education.
  * Standard reference for Inverse Transform Sampling (Ch. 8), Comparing Alternative System Configurations via Common Random Numbers (Ch. 10), and Variance-Reduction Techniques / Antithetic Variates (Ch. 11).
  * Publisher link: [McGraw-Hill Education](https://www.mheducation.com/highered/product/simulation-modeling-and-analysis-law.html)
* **Efron, B., & Tibshirani, R. J. (1993).** *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
  * Foundational reference for non-parametric bootstrap resampling and percentile confidence intervals (Ch. 6 & 13).
  * Publisher link: [Routledge / CRC Press](https://www.routledge.com/An-Introduction-to-the-Bootstrap/Efron-Tibshirani/p/book/9780412042317)

### Technical Standards & Domain Assumptions (Emergency Power Systems)
* **DIN VDE 0100-710 (IEC 60364-7-710).** *Low-voltage electrical installations – Part 7-710: Requirements for special installations or locations – Medical locations*.
  * German/international regulatory standard defining safety power supply requirements, switchover times, and minimum autonomy durations in hospitals.
  * Overview: [VDE Verlag](https://vde-verlag.de/) / [Elektrofachkraft Fachartikel](https://www.elektrofachkraft.de/sicheres-arbeiten/vde-0100-710-norm-fuer-niederspannungsanlagen-in-praxen-und-kliniken)
* **IEEE Std 446-1995 (IEEE Orange Book).** *IEEE Recommended Practice for Emergency and Standby Power Systems for Industrial and Commercial Applications*.
  * Engineering standard for reliability modeling, generator sizing, fuel storage, and maintenance practices of standby power systems (Ch. 8–10).
  * Standard reference: [IEEE Standards Association](https://standards.ieee.org/ieee/446/669/)
* **Technical & Economic Parameter Calibration:**
  * Specific fuel consumption (`0.27 L/kWh` at full load plus part-load penalty) and unit rating (`600 kW` / `~750 kVA`) are calibrated to typical commercial diesel standby generator specifications (e.g., MTU, Caterpillar, Cummins).
  * Outage duration distribution (`Weibull, k = 0.85, scale = 2.0`), start reliability (`p = 0.96`), and maintenance/repair cost figures (`15,000 EUR/yr`, `8,000 EUR/defect`) are stylized modeling assumptions chosen to reflect realistic hospital risk-cost trade-offs.

### Software & Libraries
* **NumPy (`numpy`):** Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. [numpy.org](https://numpy.org)
* **Matplotlib (`matplotlib`):** Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. [matplotlib.org](https://matplotlib.org)
* **pytest (`pytest`):** Krekel, H., et al. pytest testing framework. [docs.pytest.org](https://pytest.org)
## 6. Sources

### Course Material
* **Mangold, B. (2026).** *SimTools (Simulation Tools)* – Lecture Notes (3rd Semester, B.Sc. Social Data Science & Communication, TH Nürnberg Georg Simon Ohm).
  * Core concepts applied: Monte Carlo simulation design, Inverse Transform Sampling, Common Random Numbers (CRN), Variance-Reduction Techniques (Antithetic Variates), and non-parametric Bootstrap confidence intervals.

### Methodological Literature (Simulation & Statistics)
* **Law, A. M. (2015).** *Simulation Modeling and Analysis* (5th ed.). McGraw-Hill Education.
  * Standard reference for Inverse Transform Sampling (Ch. 8), Comparing Alternative System Configurations via Common Random Numbers (Ch. 10), and Variance-Reduction Techniques / Antithetic Variates (Ch. 11).
  * Publisher link: [McGraw-Hill Education](https://www.mheducation.com/highered/product/simulation-modeling-and-analysis-law.html)
* **Efron, B., & Tibshirani, R. J. (1993).** *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
  * Foundational reference for non-parametric bootstrap resampling and percentile confidence intervals (Ch. 6 & 13).
  * Publisher link: [Routledge / CRC Press](https://www.routledge.com/An-Introduction-to-the-Bootstrap/Efron-Tibshirani/p/book/9780412042317)

### Technical Standards & Domain Assumptions (Emergency Power Systems)
* **DIN VDE 0100-710 (IEC 60364-7-710).** *Low-voltage electrical installations – Part 7-710: Requirements for special installations or locations – Medical locations*.
  * German/international regulatory standard defining safety power supply requirements, switchover times, and minimum autonomy durations in hospitals.
  * Overview: [VDE Verlag](https://vde-verlag.de/) / [Elektrofachkraft Fachartikel](https://www.elektrofachkraft.de/sicheres-arbeiten/vde-0100-710-norm-fuer-niederspannungsanlagen-in-praxen-und-kliniken)
* **IEEE Std 446-1995 (IEEE Orange Book).** *IEEE Recommended Practice for Emergency and Standby Power Systems for Industrial and Commercial Applications*.
  * Engineering standard for reliability modeling, generator sizing, fuel storage, and maintenance practices of standby power systems (Ch. 8–10).
  * Standard reference: [IEEE Standards Association](https://standards.ieee.org/ieee/446/669/)
* **Technical & Economic Parameter Calibration:**
  * Specific fuel consumption (`0.27 L/kWh` at full load plus part-load penalty) and unit rating (`600 kW` / `~750 kVA`) are calibrated to typical commercial diesel standby generator specifications (e.g., MTU, Caterpillar, Cummins).
  * Outage duration distribution (`Weibull, k = 0.85, scale = 2.0`), start reliability (`p = 0.96`), and maintenance/repair cost figures (`15,000 EUR/yr`, `8,000 EUR/defect`) are stylized modeling assumptions chosen to reflect realistic hospital risk-cost trade-offs.

### Software & Libraries
* **NumPy (`numpy`):** Harris, C. R., et al. (2020). Array programming with NumPy. *Nature*, 585, 357–362. [numpy.org](https://numpy.org)
* **Matplotlib (`matplotlib`):** Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. [matplotlib.org](https://matplotlib.org)
* **pytest (`pytest`):** Krekel, H., et al. pytest testing framework. [docs.pytest.org](https://pytest.org)
