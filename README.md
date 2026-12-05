# Transonic Airfoil Surrogate Modeling

How accurately can a model predict the surface pressure distribution on an unseen airfoil? If the goal is to locate a sharp pressure rise, is it more accurate to predict its location directly or extract it from the predicted pressure curve?

This project tests two approaches on the AIAA Applied Surrogate Modeling Workshop benchmark. One predicts the location directly from airfoil shape and flow conditions. The other predicts the pressure along both surfaces and extracts the strongest rise from the upper-surface curve.

The **Fourier neural operator (FNO)** gave the lowest average location error on the 10 qualifying official test cases. Its strongest predicted rise was **2.60% of chord** from the CFD location on average, compared with **3.23%** for direct ridge regression and **5.80%** for a multilayer perceptron (MLP).

**[Explore the 10 official test cases](./airfoil_demo.html)** · Download the raw HTML file and open it in a browser. Select an airfoil to compare its geometry, CFD pressure curve, model predictions, and predicted rise locations.

<img width="916" alt="SU2 Mach field around Sample 341 with the Mach 1 contour outlined in black" src="https://github.com/user-attachments/assets/a1736296-dc79-4059-87a5-dea2c3bffa7f" />

*Independent SU2 simulation of Sample 341 at freestream Mach 0.749. The black line marks Mach 1. The downstream edge of the upper-surface supersonic pocket aligns with a sharp pressure rise near 46% chord.*

On the 10 qualifying AIAA test cases, predicting the full pressure curve with a Fourier neural operator (FNO) located the sharpest pressure rise more accurately on average than predicting its location directly with ridge regression: **2.60% vs. 3.23% of chord**. Yet inside the 2%-chord window where CFD showed its strongest rise, the FNO captured a median of only **25.9%** of the pressure increase.

## Official test results

I evaluated surface pressure on **all 100 official test cases**. For the location comparison, I used the **10 cases** where CFD showed a pressure-coefficient rise of at least 0.20 across a window 2% of the chord wide. A location error of 3% chord means, for example, predicting the rise at 36% chord when CFD places it at 33%.

| Method | Surface pressure MAE, all 100 cases | Rise-location MAE, 10 qualifying cases |
|---|---:|---:|
| Median location from qualifying training cases | — | 17.73% chord |
| MLP pressure curve | 0.0321 | 5.80% chord |
| Direct ridge regression | — | 3.31% chord |
| Direct ridge, bounded to the search interval | — | 3.23% chord |
| FNO pressure curve | **0.0184** | **2.60% chord** |

Direct ridge placed the rise closer to CFD than the MLP on **7 of 10 cases**. The FNO changed the result of that comparison: extracting the peak from its pressure curve gave a lower average location error than predicting the location directly.

The FNO still struggled with the pressure change inside the jump. In the exact 2%-chord window where CFD showed its strongest rise, the FNO captured a median of **25.9% of the CFD rise**. Both smoothing and a small displacement can reduce this score. The viewer shows the curve and the location marker together so you can see what happened on each airfoil.

## Data and models

I used **Case 3 (Airfoil)** from the AIAA Applied Surrogate Modeling Workshop. I split the 497 supplied training cases into **397 training cases and 100 validation cases**, keeping identical airfoil geometries in the same split. I evaluated the selected models on the separate official test set.

Each CFD case contains 512 surface points, but the points occupy different chordwise positions across geometries. Even the array index of the nose ranges from 222 to 234. I split each contour at the nose and interpolated the upper and lower surfaces separately onto **256 shared, cosine-spaced stations per side**. Each pressure output then refers to the same surface and chord position across cases.

| Model | Inputs and prediction |
|---|---|
| Mean pressure curve | Predicts the average training pressure at each station for every case. |
| Ridge pressure model | Uses Mach number, angle of attack, Reynolds number, and nine CST shape coefficients to predict 512 pressure values. |
| MLP | Uses the same 12 inputs and two 64-unit ReLU hidden layers to predict the full pressure curve. |
| Direct ridge | Uses the same 12 inputs to predict the location of the strongest upper-surface rise. Trained on qualifying training cases. |
| 1D FNO | Takes chord position, upper and lower surface heights, Mach number, angle of attack, and Reynolds number at each station. Predicts upper and lower pressure using three Fourier layers with 24 hidden channels and 16 retained modes per layer. |

The FNO operates along the ordered chord stations. Each layer combines information across stations through a Fourier transform and applies a learned local transformation at each station. The FNO also receives a different representation of airfoil geometry than the MLP, so the comparison measures the performance of each complete model setup.

I fitted input scaling on the training cases and selected the MLP and FNO checkpoints using validation pressure MAE.

## Validation results

Pressure MAE is the mean absolute error in surface pressure coefficient, averaged equally across all 512 stations and all validation cases. For pressure-derived lift, I integrated each predicted pressure distribution around the airfoil and compared it with the same calculation using CFD pressures.

| Method | Pressure MAE, 100 cases | Pressure-derived lift MAE, 100 cases | Rise-location MAE, 9 qualifying cases |
|---|---:|---:|---:|
| Mean training pressure curve | 0.2022 | — | — |
| Ridge pressure model | 0.0540 | 0.03284 | — |
| MLP pressure curve | 0.0319 | 0.02338 | 19.33% chord |
| Direct ridge, bounded | — | — | 6.63% chord |
| FNO pressure curve | **0.0187** | — | **3.42% chord** |

Dashes indicate an unreported or inapplicable metric. The MLP reduced validation pressure error by **41%** and pressure-derived lift error by **29%** relative to the ridge pressure model. The FNO reduced pressure error by a further **41%** relative to the MLP.

### Where the MLP struggled on Sample 325

<img width="703" alt="CFD and MLP upper-surface pressure curves for Sample 325. Shaded windows mark each curve’s strongest pressure rise." src="https://github.com/user-attachments/assets/2fcc7919-bd6e-4aea-9e26-eb4f82d177c1" />

*Sample 325 at Mach 0.70 and 4.8° angle of attack. I selected this case because it had the largest ridge pressure error on validation.*

The CFD curve holds near a pressure coefficient of −1.7 before rising sharply at **33.3% chord**. The MLP predicts an exaggerated suction peak near the nose and places its strongest recovery near **12% chord**. On the same airfoil, the FNO placed the rise at **35.3% chord**.

The pressure-derived lift coefficient was **0.8185** for CFD, **0.7899** for ridge, and **0.8837** for the MLP. Ridge was closer on this case even though the MLP had lower lift error across the validation set.

## Measuring a sharp pressure rise

I slid a window **2% of chord wide** along each upper-surface pressure curve, with window centers from 10% to 85% chord. At each center, I measured the increase in pressure coefficient from the left edge to the right edge. The location assigned to each curve is the center of its strongest rise.

A case qualified when the strongest **CFD** rise was at least **0.20**. Using CFD to select cases keeps a model’s missed jumps in the evaluation. This criterion identifies a surface-pressure feature. Establishing whether that feature corresponds to a shock requires additional flow information, such as the local Mach field.

| Median fraction of CFD peak rise captured across 9 qualifying validation cases | Ridge pressure curve | MLP | FNO |
|---|---:|---:|---:|
| At the model’s own strongest rise | 21.5% | 39.0% | — |
| At the location of the strongest CFD rise | 6.8% | 12.2% | 24.4% |

The first row gives the model credit for a strong rise anywhere in the search interval. The second measures how much pressure recovery it predicts **where CFD places the feature**.

I also trained the MLP with an extra loss term on the pressure change across each 2%-chord window. With equal weights on pressure MSE and pressure-rise MSE, validation pressure MAE increased from **0.0319 to 0.0327**, and the median rise captured at the CFD location fell from **12.2% to 10.8%**. I retained the original MLP for the test comparison.

## Independent CFD comparison on Sample 341

I ran SU2 on the benchmark airfoil at **Mach 0.749**, **1.047° angle of attack**, and **Reynolds number 1.85 million**. I used the Mach field shown above to inspect the flow around the upper-surface pressure rise, then applied the same 2%-chord measurement to the SU2 and AIAA pressure curves.

<img width="790" alt="Sample 341 upper-surface pressure from AIAA and SU2. SU2 places the sharp rise slightly farther downstream." src="https://github.com/user-attachments/assets/2e766939-6d5d-4a63-95a6-8e8cd95adaa0" />

| Sample 341 result | AIAA benchmark | Independent SU2 run |
|---|---:|---:|
| Strongest pressure-rise location | 43.1% chord | 46.3% chord |
| Pressure-coefficient rise over 2% chord | 0.201 | 0.221 |

SU2 reproduced the upper-surface pressure plateau and placed the sharp recovery about **3% chord downstream** of the benchmark. The run reached its iteration limit before meeting the residual target, so I treat the location offset as preliminary.

### Lift calculation check

I integrated the original CFD pressures over straight panels around each airfoil and projected the resulting force onto the lift direction. Across the 100 validation cases, this reproduced the benchmark’s reported lift coefficients with an MAE of **0.00007**. Resampling the CFD pressures changed the integrated lift coefficient by **0.00003** on average.

## Run the notebook

1. Download Case 3 (Airfoil) from the [AIAA benchmark file share](https://www.aiaa-appliedsurrogate.org/file-share).
2. Place the supplied `readSamples.py`, `TrainData/`, and `TestData/` beside `explore.ipynb`. Keep `airfoil_demo.py` in the same folder.
3. Install the dependencies.

   ```bash
   python -m pip install numpy matplotlib scikit-learn torch jupyter
   ```

4. Open `explore.ipynb` and run the cells in order. The final viewer cell writes `airfoil_demo.html`, which opens locally in a browser.
