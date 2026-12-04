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

## Next step

Fit a ridge regression baseline using Mach number, angle of attack, Reynolds number, and nine airfoil shape coefficients. Compare its predicted pressure curves with CFD on held-out geometries.
