# 🚗 Traffic Flow Prediction Using Differential Equations

A complete Streamlit application that predicts traffic flow using **ODE (Ordinary Differential Equations)** and **PDE (Partial Differential Equations - LWR Model)** with the Greenshields fundamental diagram.

## 🌟 Features

- **🤖 Automatic Area Type Detection**: Input only location; system auto-detects area type (Highway/Urban/Rural/Suburban)
- **📊 Animated Visualization**: Watch traffic density evolve in real-time
- **🔬 Physics-Based Models**: 
  - ODE model: `dN/dt = λ - μ`
  - PDE model: LWR (Lighthill-Whitham-Richards) with Greenshields fundamental diagram
- **⚙️ Auto-Generated Parameters**: Intelligent parameter generation based on area characteristics
- **📈 Detailed Metrics**: Density, speed, flow, and congestion analysis
- **💾 Downloadable Results**: Export prediction graphs as PNG

## 📋 Project Structure

```
traffic_prediction/
│
├── app.py                          # Main Streamlit application
├── simulation.py                   # Simulation engine and visualization
├── requirements.txt               # Python dependencies
│
└── models/
    ├── __init__.py               # Package initialization
    └── differential_equations.py  # ODE and PDE implementations
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip or conda

### Installation

1. Clone or navigate to the project directory:
```bash
cd traffic_prediction
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

```bash
streamlit run app.py
```

The app will open in your default web browser at `http://localhost:8501`

## 📖 Usage

1. **Enter Location** (sidebar): Type a location like:
   - "Mumbai Highway" → detects as Highway
   - "NYC Downtown" → detects as Urban
   - "Village Road" → detects as Rural
   - "Bangalore Suburbs" → detects as Suburban

2. **View Auto-Generated Parameters**: System automatically creates:
   - Initial Density (vehicles/km)
   <!--
      Consolidated README: combines all documentation into a single authoritative file.
      This file includes project overview, quick start, mathematical formulations, numerical
      methods, library usage, and explicit mapping between code and math.
      Note: Per request, auxiliary markdown files have been removed from the repository.
   -->

   # Traffic Prediction — Project README

   **Project**: Traffic Flow Prediction using Differential Equations (ODE + PDE LWR)

   **Status**: Production-ready (consolidated docs) — last update: 2025-11-28

   ---

   **Purpose**: This repository provides a Streamlit application that predicts traffic
   behaviour on a single road segment using physics-based models: a simple ODE model
   and a PDE (LWR) model with the Greenshields fundamental diagram. The UI auto-detects
   an area type from a location string and generates realistic parameters for simulation.

   **Files of interest**: `app.py`, `simulation.py`, `config.py`, `test_models.py`,
   `models/differential_equations.py`, `requirements.txt`

   ---

   **How this README is organized**
   - Quick start (run the app and tests)
   - High-level architecture and data flow
   - Mathematical models and formulas (KaTeX-ready inline LaTeX)
   - Numerical methods and stability notes
   - Libraries and their role in the project
   - Code ↔ math relationship (class and function mapping to formulas)
   - File map and where to change parameters
   - Tests, verification and deletion note

   ---

   **Quick Start**

   1) Create and activate a Python 3.8+ environment and install dependencies:

   ```powershell
   cd "c:\Users\Asus\Downloads\Traffic Prediction\traffic_prediction"
   pip install -r requirements.txt
   ```

   2) Run the Streamlit app:

   ```powershell
   streamlit run app.py
   ```

   3) Run unit tests:

   ```powershell
   python test_models.py
   ```

   ---

   **High-level Architecture & Data Flow (summary)**

   - User provides a `location` string in the sidebar of `app.py`.
   - `AreaTypeDetector` in `simulation.py` detects area type and generates parameters.
   - `TrafficSimulation` (in `simulation.py`) initializes `TrafficPDEModel` (in
      `models/differential_equations.py`) and runs `simulate()`.
   - Numerical solution produces `rho_history` (density over space × time), metrics
      (average density/speed/flow, congestion index), plots and downloadable PNG.

   ---

   **Mathematical Models (concise, with formulas)**

   1) ODE model (vehicle count dynamics):

   Inline form:

   $dN/dt = \lambda - \mu$

   Density (vehicles per km):

   $\rho(t) = N(t) / L$

   Greenshields velocity (used for mapping to speed):

   $v(\rho) = v_{\max} \left(1 - \frac{\rho}{\rho_{\max}}\right)$

   Flow:

   $q(\rho) = \rho\, v(\rho)$

   2) PDE model — LWR (conservation law):

   Conservation equation:

   $$
   \frac{\partial \rho}{\partial t} + \frac{\partial q(\rho)}{\partial x} = 0
   $$

   Using the fundamental diagram $q(\rho)=\rho v(\rho)$ and Greenshields velocity,
   we can write a quasi-linear form:

   $$
   \frac{\partial \rho}{\partial t} + \frac{dq}{d\rho}(\rho)\ \frac{\partial \rho}{\partial x} = 0
   $$

   Wave speed (derivative):

   $$
   \frac{dq}{d\rho} = v_{\max}\left(1 - 2\frac{\rho}{\rho_{\max}}\right)
   $$

   Notes:
   - The PDE is hyperbolic; characteristics travel at speed $dq/d\rho$.
   - Upwind differencing is used in `simulate()` to handle propagation direction.

   ---

   **Numerical Method & Parameters**

   - Spatial grid: $x \in [0, L]$ with spacing `dx` (default 0.1 km).
   - Time grid: $t \in [0, T]$ with step `dt` (default 0.03 hours).
   - Upwind finite-difference scheme is applied pointwise using the sign of
      $dq/d\rho$ to choose forward/backward differences.
   - Boundary conditions: Dirichlet-type using inflow/outflow densities computed
      from rates (converted to density via an approximate relation in code).

   Stability:
   - CFL-like considerations apply. The code uses modest defaults (`dx=0.1`,
      `dt=0.03`) suitable for the example road lengths; if you change them, ensure
      the time step is small enough to respect wave propagation speeds.

   ---

   **Libraries & Use in Project**

   - `streamlit`: App UI and interaction (`app.py`).
   - `numpy`: Numerical arrays and vectorized computations (all models and sim).
   - `matplotlib`: Plotting and animation; `FuncAnimation` used for the animation.
   - `pandas`: Small usage for tabular metric display (if present in code flows).
   - `geopy`: Optional/future — for geocoding or location services.

   Installable via `pip install -r requirements.txt`.

   ---

   **Code ↔ Mathematical Mapping (explicit)**

   - `models/differential_equations.py`:
      - `TrafficODEModel.compute_flow(time)` implements $N(t)=N_0+(\lambda-\mu)t$, returns
         $(\rho,q,v)$ using Greenshields mapping.
      - `TrafficPDEModel.greenshields_velocity(rho)` returns $v(\rho)=v_{\max}(1-\rho/\rho_{\max})$.
      - `TrafficPDEModel.greenshields_flow(rho)` returns $q(\rho)=\rho\,v(\rho)$.
      - `TrafficPDEModel.greenshields_dq_drho(rho)` returns $dq/d\rho$ (wave speed).
      - `TrafficPDEModel.simulate(dx,dt,total_time)` is the upwind finite-difference solver
         for $\partial_t \rho + (dq/d\rho)\partial_x\rho=0$ and enforces physical bounds.

   - `simulation.py`:
      - `AreaTypeDetector.detect_area_type(location)` maps free-text to area type and keywords.
      - `AreaTypeDetector.get_parameters(area_type)` samples realistic ranges (initial density,
         `vmax`, `rho_max`, inflow/outflow, `road_length`) used as inputs to models.
      - `TrafficSimulation.run_simulation(dx,dt,total_time)` calls the PDE simulator and
         post-processes `rho_history` to compute metrics via `compute_final_metrics()`.
      - `create_animated_plot()` and `create_static_plot()` map numeric arrays to plots.

   - `app.py`:
      - UI glue: takes user input, calls `AreaTypeDetector`, initializes `TrafficSimulation`,
         runs the simulation, displays metrics and plots, and provides a PNG download.

   ---

   **File map & where to edit**

   - `app.py` — UI, session state, progress bar, download button; change top-level defaults or
      how results are presented.
   - `simulation.py` — area detection and visualization helpers; change keyword lists or
      visualization style.
   - `models/differential_equations.py` — core math: change fundamental diagram or solver.
   - `config.py` — global constants and simulation presets (if present in your copy).
   - `test_models.py` — unit-tests for models and simulation; run to verify changes.

   ---

   **Tests & Verification**

   - Run `python test_models.py` to execute the self-contained test harness which validates:
      - Greenshields velocity and flow calculations
      - Wave-speed computation
      - PDE simulation shapes and stability for a short run
      - Area-detection and parameter generation logic

   **Deleted auxiliary documentation**: Per your request, the separate markdown files
   `ARCHITECTURE.md`, `FILE_INDEX.md`, `PROJECT_SUMMARY.md`, `QUICK_START.md`, and
   `VERIFICATION.md` have been removed to keep the repository centered on this
   single consolidated `README.md`. All content from those files is incorporated
   here.

   ---

   **Examples & Quick Usage**

   - Example — run a quick scenario from terminal (default parameters):

   ```powershell
   cd "c:\Users\Asus\Downloads\Traffic Prediction\traffic_prediction"
   streamlit run app.py
   ```

   - Example — run unit tests:

   ```powershell
   python test_models.py
   ```

   ---

   **Notes, Limitations & Extensions**

   - Limitations: single-lane homogeneous traffic, fixed inflow/outflow, simplified
      Greenshields FD, no incidents/merges. See `models/differential_equations.py` to
      replace the fundamental diagram or add multi-class vehicles.
   - Extensions: multi-lane models, time-varying inflow, data-driven parameter
      estimation, ML hybrid models, REST API wrapper for batch predictions.

   ---

   If you want, I can now run the tests, or commit these changes and remove the
   deleted files from git. Which would you like me to do next?

   ---

   © Traffic Prediction Project — consolidated README
