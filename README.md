<img width="916" height="346" alt="image" src="https://github.com/user-attachments/assets/a1736296-dc79-4059-87a5-dea2c3bffa7f" />

*Sample 341 at freestream Mach 0.749. The black line marks Mach 1. The downstream edge of the supersonic pocket aligns with the sharp pressure rise near 46% chord.*

# Transonic Airfoil Surrogate Modeling

Can a model predict the pressure distribution on an unseen airfoil? And if the quantity of interest is the location of a sharp pressure rise, is it better to predict that location directly or extract it from the predicted pressure curve?

I compared both approaches using CFD data from the AIAA Applied Surrogate Modeling Workshop. On the official test set, directly predicting the location with ridge regression gave a mean error of **3.23% of chord**, compared with **5.80%** for the location extracted from a neural network’s pressure curve. Direct ridge was closer on **7 of the 10 qualifying airfoils**.

## Official test results

The benchmark test set contains 100 cases. I evaluated full pressure curves on all 100 and pressure-rise location on the 10 cases that met the CFD criterion described below.

| Location method | Validation MAE (% chord, 9 cases) | Official test MAE (% chord, 10 cases) |
|---|---:|---:|
| Median location from qualifying training cases | 16.39 | 17.73 |
| Strongest rise in the MLP pressure curve | 19.33 | 5.80 |
| Direct ridge regression | 12.12 | 3.31 |
| Direct ridge, bounded to the search interval | **6.63** | **3.23** |

MAE is mean absolute error. A location error of 3% chord means, for example, predicting a rise at 36% chord when CFD places it at 33%.

On the official test, direct ridge reduced location error by **44%** relative to extracting the peak from the MLP curve. Only one raw ridge prediction fell outside the search interval, so bounding the predictions changed test MAE only slightly, from 3.31% to 3.23%. With ten qualifying test cases, I report the head-to-head count alongside the average.

## Predicting the full pressure curve

Each model predicts the upper- and lower-surface pressure coefficient, C<sub>p</sub>, from Mach number, angle of attack, Reynolds number, and nine CST coefficients describing the airfoil shape. The mean-curve baseline predicts the average training pressure distribution for every case.

| Model | Validation pressure MAE (C<sub>p</sub>) | Validation pressure-derived lift MAE (C<sub>l</sub>) |
|---|---:|---:|
| Mean training pressure curve | 0.2022 | — |
| Ridge regression | 0.0540 | 0.03284 |
| Multilayer perceptron (MLP) | **0.0319** | **0.02338** |

The MLP reduced validation MAE by **41% for surface pressure** and **29% for pressure-derived lift** relative to ridge. Its pressure MAE on all 100 official test cases was **0.0321**, close to its validation result. Pressure MAE weights each sampled surface station equally.

### A failure case: Sample 325

<img width="703" alt="CFD and MLP upper-surface pressure curves for Sample 325. Shaded windows mark the strongest pressure rise in each curve." src="https://github.com/user-attachments/assets/2fcc7919-bd6e-4aea-9e26-eb4f82d177c1" />

**Mach 0.70, angle of attack 4.8°.** Sample 325 had the largest ridge pressure error in validation. The CFD curve holds near C<sub>p</sub> = −1.7 before a sharp pressure rise around **33% chord**. The MLP smooths over that feature. Its strongest rise occurs near **12% chord**, as the pressure recovers from an exaggerated suction peak near the nose.

The pressure-derived lift coefficient was **0.8185** for CFD, **0.7899** for ridge, and **0.8837** for the MLP. Ridge was closer on this airfoil even though the MLP had lower lift error across the full validation set.

## Measuring pressure-rise strength and location

I slid a window **2% of chord wide** along the upper surface, with window centers from 10% to 85% chord. At each center, I measured the increase in C<sub>p</sub> from the left edge to the right edge. A case qualified if its largest CFD rise was at least **0.20**. This is an operational definition of a sharp pressure recovery. Confirming a shock would require additional flow information, such as a local Mach-number field.

For the nine qualifying validation cases, I compared each model’s pressure rise with the CFD peak in two ways:

| Median fraction of CFD peak rise captured | Ridge curve | MLP curve |
|---|---:|---:|
| At the model’s own strongest rise | 21.5% | 39.0% |
| At the location of the strongest CFD rise | 6.8% | 12.2% |

The first row asks how sharp a rise the model produces anywhere in the search interval. The second asks how much pressure recovery it predicts **where CFD places the feature**. The gap between these measurements motivated the direct-location experiment.

For that experiment, I trained a separate ridge regressor on qualifying training cases. It uses the same 12 inputs but predicts a single value: the chordwise location of the strongest CFD rise. I compared its raw output with a version clipped to the known search interval. The location scores are conditional on a qualifying CFD rise being present; detecting whether a rise exists is a separate task.

### Training experiment: pressure-rise loss

I also trained the same MLP with an extra loss term penalizing errors in the upper-surface pressure change across each 2%-chord window. With equal weights on pressure MSE and pressure-rise MSE, validation pressure MAE increased from **0.0319 to 0.0327**, and median rise captured at the CFD location fell from **12.2% to 10.8%**. I retained the original MLP for the official test comparison.

## Data and preprocessing

I used **Case 3 (Airfoil)** from the AIAA Applied Surrogate Modeling Workshop. The supplied training folder contained 497 CFD cases. I used 397 for training and 100 for validation, keeping identical geometries in the same split. I evaluated the frozen methods on the separate official test set.

Each CFD case contains 512 surface points. Their positions vary by geometry: even the index of the airfoil nose ranges from 222 to 234 across the training data. I split each contour at the nose and interpolated each surface separately onto **256 shared, cosine-spaced chord stations**. Each output index then corresponds to the same surface and chord position across cases.

<img width="712" alt="Airfoil pressure distributions showing how surface pressure varies along the chord" src="https://github.com/user-attachments/assets/8ca1c58a-b585-475b-adb8-e650c450afac" />

**Sample 341 · Mach 0.75 · 1° angle of attack.** The upper-surface pressure rises sharply around 43% chord. A small chordwise displacement can put a prediction on the opposite side of that jump.

## Model and lift verification

The PyTorch MLP has two 64-unit hidden layers with ReLU activations and 512 pressure outputs. Input scaling was fitted on training data. I trained with mean squared error and selected the checkpoint with the lowest validation pressure MAE.

To calculate pressure-derived lift, I integrated pressure over straight panels around the airfoil contour and projected the resulting force onto the lift direction. With the original CFD pressures, this reproduced the reported lift coefficients to **0.00007 MAE** across validation. Resampling the CFD pressures changed the integrated lift coefficient by **0.00003** on average.

### Independent CFD comparison on Sample 341

I ran SU2 on the benchmark airfoil at Mach 0.749, 1.047° angle of attack,
and Reynolds number 1.85 million. The Mach 1 contour outlines a supersonic
pocket whose downstream edge aligns with the sharp upper-surface pressure rise.

<img width="2110" height="1064" alt="sample_341_mach_field" src="https://github.com/user-attachments/assets/8baee614-8c0b-400b-9d0b-b5231efb1d25" />

<img width="790" height="390" alt="image" src="https://github.com/user-attachments/assets/2e766939-6d5d-4a63-95a6-8e8cd95adaa0" />


Using a 2%-chord window, SU2 placed the strongest pressure rise at 46.3%
chord, about 3.1% of chord downstream of AIAA. The pressure-coefficient
rise was 0.221 in SU2 and 0.201 in AIAA. The SU2 run reached its iteration
limit before meeting the residual target, so the offset is preliminary.

## Run the notebook

1. Download Case 3 (Airfoil) from the [AIAA benchmark file share](https://www.aiaa-appliedsurrogate.org/file-share).
2. Place `readSamples.py`, `TrainData/`, and `TestData/` beside `explore.ipynb`.
3. Install the dependencies:

   ```bash
   python -m pip install numpy matplotlib scikit-learn torch jupyter
   ```

4. Open `explore.ipynb` and run the cells in order.
