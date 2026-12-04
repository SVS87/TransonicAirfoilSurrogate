# Transonic Airfoil Surrogate

Can a model predict the pressure distribution on an unseen airfoil and locate a shock on its upper surface? The purpose of this study is to approach this question using CFD results from the AIAA Applied Surrogate Modeling Workshop.

## Progress

The notebook loads 497 training cases and plots the upper and lower surface pressure coefficient (Cp) for each airfoil. Each case has 512 surface points, but their chordwise positions vary across cases. I resample each surface onto a shared 256-point grid so that each prediction corresponds to the same location on the airfoil.

Sample 341 shows why this matters. At Mach 0.75 and 1° angle of attack, its upper-surface pressure rises sharply around 43% chord. A model could predict the overall curve well and still miss the location of that jump.

<img width="712" height="392" alt="image" src="https://github.com/user-attachments/assets/8ca1c58a-b585-475b-adb8-e650c450afac" />


## Run the notebook

1. Download Case 3 (Airfoil) from the [AIAA benchmark file share](https://www.aiaa-appliedsurrogate.org/file-share).
2. Place the supplied `readSamples.py` and the `TrainData/` folder beside `explore.ipynb`.
3. Install the dependencies with `python -m pip install numpy matplotlib jupyter`.
4. Open `explore.ipynb` and run the cells in order.


## Ridge regression baseline

I trained ridge regression on 397 CFD cases and evaluated it on 100
held-out cases, keeping identical airfoil geometries in the same split.
The inputs were Mach number, angle of attack, Reynolds number, and nine
CST shape coefficients. The model predicted upper- and lower-surface Cp
at 256 chordwise stations per side.

| Model | Validation MAE in Cp |
|---|---:|
| Mean training pressure curve | 0.2022 |
| Ridge regression | 0.0540 |

Ridge reduced MAE by 73% and beat the mean-curve baseline on all 100
validation cases. Its worst case was Sample 325 (Mach 0.70, AoA 4.8°,
MAE 0.160). The CFD upper-surface curve shows a pressure plateau followed
by a sharp rise near x/c = 0.33. Ridge predicted gradual pressure recovery
and missed the jump.

<img width="1190" height="390" alt="image" src="https://github.com/user-attachments/assets/d15ed829-f300-47ef-ab95-754bca6a270d" />
