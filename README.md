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
* **Methodological Literature:**
