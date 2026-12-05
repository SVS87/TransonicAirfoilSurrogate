# Transonic Airfoil Surrogate

I trained a neural network to predict surface pressure on unseen airfoil geometries using CFD data from the AIAA Applied Surrogate Modeling Workshop. On 100 validation cases, it reduced mean absolute error by **41% for surface pressure** and **29% for pressure-derived lift** relative to ridge regression.

Sharp pressure rises were harder to capture. Across nine qualifying cases, the network reproduced a median of **12.2% of the pressure rise at the location identified by CFD**.

## Validation results

I used 497 cases from the benchmark’s training folder, with 397 cases for training and 100 for validation. Cases with identical airfoil geometries stayed in the same split. Each model predicted the upper- and lower-surface pressure coefficient, C<sub>p</sub>, from Mach number, angle of attack, Reynolds number, and nine CST coefficients describing the airfoil shape.

| Model | Surface pressure MAE (C<sub>p</sub>) | Pressure-derived lift MAE (C<sub>l</sub>) |
|---|---:|---:|
| Mean training pressure curve | 0.2022 | — |
| Ridge regression | 0.0540 | 0.03284 |
| Multilayer perceptron (MLP) | 0.0319 | 0.02338 |

MAE is mean absolute error. For pressure, I averaged the absolute prediction error across all 512 output stations and all validation cases. For lift, I integrated each predicted pressure distribution around the airfoil and compared it with the same calculation using CFD pressures.

### Where the MLP struggled

<img width="703" alt="Upper-surface pressure on Sample 325. The CFD and MLP curves have their strongest pressure rises at different chord positions." src="https://github.com/user-attachments/assets/2fcc7919-bd6e-4aea-9e26-eb4f82d177c1" />

**Sample 325 · Mach 0.70 · 4.8° angle of attack.** I selected this case because it had the highest ridge validation error. The CFD curve holds near C<sub>p</sub> = −1.7 before a sharp pressure rise around 33% chord. The MLP predicts a stronger suction peak near the nose and a more gradual recovery downstream. Each shaded band marks the strongest rise over a window 2% of the chord wide. For the MLP, that window falls near 12% chord.

The local error also affected the net load on this case. CFD gave a pressure-derived C<sub>l</sub> of **0.8185**. Ridge predicted **0.7899**, while the MLP predicted **0.8837**. Although the MLP had lower lift error across the validation set, ridge was closer on this airfoil.

### Pressure-rise strength and location

To see how often the Sample 325 behavior appeared elsewhere, I slid a 2%-chord window along each upper-surface pressure curve, with window centers between 10% and 85% chord. Nine of the 100 validation cases had a CFD pressure rise of at least 0.20 in C<sub>p</sub> within one of those windows. This criterion identifies sharp surface-pressure recoveries. Confirming a shock would require additional flow information, such as a local Mach-number field.

For each of the nine cases, I divided the predicted pressure rise by the strongest CFD rise. I evaluated the prediction at two locations:

| Median fraction of CFD peak rise captured | Ridge | MLP |
|---|---:|---:|
| At the model’s own strongest rise | 21.5% | 39.0% |
| At the location of the strongest CFD rise | 6.8% | 12.2% |

The first row measures how sharp a rise the model produced anywhere in the search region. The second asks how much of the rise it captured **where CFD placed it**. The MLP improved on ridge by both measures. Even at its own strongest location, however, its median rise was less than half the CFD value.

## Data and preprocessing

Each CFD case contains 512 surface points, but the points occupy slightly different chordwise positions across geometries. Even the array index of the nose varies from 222 to 234. To align the outputs, I split each contour at the nose and interpolated the upper and lower surfaces separately onto 256 shared, cosine-spaced stations per side.

<img width="712" alt="Airfoil pressure distributions illustrating how surface pressure varies along the chord" src="https://github.com/user-attachments/assets/8ca1c58a-b585-475b-adb8-e650c450afac" />

**Sample 341 · Mach 0.75 · 1° angle of attack.** The upper-surface pressure rises sharply around 43% chord. Features like this make chordwise alignment important: an error of a few percent of chord can put a prediction on the wrong side of a pressure jump.

## Model training and lift verification

The mean-curve baseline predicts the average training pressure distribution for every case. Ridge regression and the MLP use the same 12 inputs, with input scaling fitted on the training set. The PyTorch MLP has two 64-unit hidden layers with ReLU activations and 512 pressure outputs. I trained it using mean squared error and selected the checkpoint with the lowest validation pressure MAE.

I checked the lift calculation independently by integrating the original CFD pressures over straight panels along each airfoil contour and projecting the resulting force into the lift direction. Across the 100 validation cases, this reproduced the benchmark’s reported C<sub>l</sub> with an MAE of **0.00007**. Resampling the CFD pressures changed the integrated C<sub>l</sub> by **0.00003** on average, well below either model’s lift error.

## Run the notebook

1. Download Case 3 (Airfoil) from the [AIAA benchmark file share](https://www.aiaa-appliedsurrogate.org/file-share).
2. Place the supplied `readSamples.py` and `TrainData/` folder beside `explore.ipynb`.
3. Install the dependencies with `python -m pip install numpy matplotlib scikit-learn torch jupyter`.
4. Open `explore.ipynb` and run the cells in order.
