# UI & Mathematical Reference (Inputs, Outputs, Formulas, Code Mapping)

**Purpose**: This file documents the user interface inputs/meaning, the outputs produced by the simulation, the mathematical formulas used (ODE/PDE/Greenshields), and explicit mappings between those formulas and the Python code in this repository. Use this as a single-source reference when modifying the UI, changing model formulas, or extending the simulation.

---

**Contents**
- UI inputs (what the user sees) — meaning and typical ranges
- Outputs (what the system returns) — detailed explanation
- Core mathematical formulas and short derivation notes
- Code ↔ math mapping (functions, classes, and example code blocks)
- Quick editing pointers (where to change parameters)

---

## 1. UI Inputs (and their meanings)

All UI inputs appear in `app.py` (sidebar). The main user-driven input is:

- `location` (string)
  - What it is: free-text location entered by the user in the sidebar.
  - Meaning/use: used by `AreaTypeDetector.detect_area_type(location)` to categorize the road environment (e.g., `highway`, `urban`, `rural`, `suburban`). The detected area type determines default parameter ranges.
  - Typical examples: `"Mumbai Highway"`, `"NYC Downtown"`, `"Village Road"`.

Other parameters are auto-generated, shown to the user, and can be treated as inputs (read-only in the UI):

- `initial_density` (float, vehicles/km)
  - Meaning: initial traffic density along the road segment.
  - Typical range: area dependent (urban ~90–110, highway ~20–40, rural ~10–20).

- `vmax` (float, km/h)
  - Meaning: maximum free-flow speed used in Greenshields velocity.
  - Typical range: area dependent (urban ~35–45, highway ~80–100).

- `rho_max` (float, vehicles/km)
  - Meaning: jam density (maximum possible vehicle density on the road).
  - Typical values: 120–200 depending on area type.

- `road_length` (float, km)
  - Meaning: length of simulated road segment.
  - Typical range: urban short (1–3 km), highway long (5–15 km).

- `inflow`, `outflow` (floats, vehicles/h)
  - Meaning: boundary flow rates at left and right ends. Converted into boundary densities inside the simulator.
  - Typical ranges: `high` (2000/1800), `medium` (1200/1100), `low` (600/550).

- `dx`, `dt`, `total_time` (numerical simulation settings; typically exposed as constants or optional UI controls)
  - `dx` (km): spatial grid spacing. Default used in code: `0.1` km.
  - `dt` (hours): time step. Default used: `0.03` hours (~1.8 minutes).
  - `total_time` (hours): duration of simulation. Default used: `6.0` hours.

Button & UI actions:

- `Predict Traffic` button
  - Triggers the simulation run (`TrafficSimulation.run_simulation(dx, dt, total_time)`).

---

## 2. Outputs — what the app produces and meaning

Outputs are produced by `TrafficSimulation.run_simulation()` (result of model simulation) and displayed in `app.py`:

- `x_grid` (numpy array)
  - Meaning: spatial positions along road (km). Length = `nx = int(L/dx) + 1`.

- `time_array` (numpy array)
  - Meaning: time stamps (hours) for each simulation time step. Length = `nt = int(total_time/dt)+1`.

- `rho_history` (2D numpy array, shape `(nt, nx)`)
  - Meaning: density field, `rho[t_index, x_index]` = density (vehicles/km) at time `t` and position `x`.
  - Use: feed to plotting functions (animation and heatmap) and metrics computation.

- `metrics` (dict)
  - Keys and meanings:
    - `avg_density`: spatial average of final density (vehicles/km).
    - `max_density`: maximum density along the road (vehicles/km) at final time.
    - `avg_velocity`: average velocity from Greenshields mapping at final density (km/h).
    - `avg_flow`: average flow (vehicles/h) at final state.
    - `congestion_index`: normalized index in [0,1], typically computed as `max_density / rho_max`.
  - Use: displayed in UI metrics cards and congestion gauge.

- Plots & artifacts
  - Animated plot: line plot of `rho` vs `x` evolving over `time_array`. Created by `TrafficSimulation.create_animated_plot()`.
  - Static plot: final density distribution and a density evolution heatmap. Created by `TrafficSimulation.create_static_plot()`.
  - Download image (PNG): `get_plot_as_bytes(fig)` returns PNG bytes for downstream `st.download_button()`.

---

## 3. Core mathematical formulas (with short notes)

### ODE (vehicle count dynamics — simple model)

- Equation:

\[ \frac{dN}{dt} = \lambda - \mu \]

- Density relation:

\[ \rho(t) = \frac{N(t)}{L} \]

- Greenshields velocity mapping (applied in both ODE and PDE contexts):

\[ v(\rho) = v_{\max}\left(1 - \frac{\rho}{\rho_{\max}}\right) \]

- Flow:

\[ q(\rho) = \rho\, v(\rho) \]

Notes: the ODE model is a lumped model where total vehicles N(t) evolve over time by inflow/outflow.

### PDE (LWR — conservation law with Greenshields)

- Conservation law (LWR):

\[ \frac{\partial \rho}{\partial t} + \frac{\partial }{\partial x} q(\rho) = 0 \]

- Using `q(\rho)=\rho v(\rho)` and Greenshields, rewrite into quasi-linear form:

\[ \frac{\partial \rho}{\partial t} + \frac{dq}{d\rho}(\rho) \frac{\partial \rho}{\partial x} = 0 \]

- Wave speed (derivative):

\[ \frac{dq}{d\rho} = v_{\max}\left(1 - 2\frac{\rho}{\rho_{\max}}\right) \]

Numerical discretization: upwind finite difference is used; the sign of `dq/d\rho` determines backward vs forward spatial differences.

---

## 4. Code ↔ Math mapping (snippets and explanations)

Below are the main functions/classes and how they implement the math. Code excerpts are taken from the repo and simplified for clarity.

### 4.1 `models/differential_equations.py` — core model

- Greenshields velocity (maps formula to code):

```python
# models/differential_equations.py
def greenshields_velocity(self, rho: np.ndarray) -> np.ndarray:
    # v(rho) = vmax * max(0, 1 - rho / rho_max)
    return self.vmax * np.maximum(0, 1 - rho / self.rho_max)
```

Explanation: This implements $v(\rho)=v_{\max}(1-\rho/\rho_{\max})$ but clamps at 0 to avoid negative speeds.

- Flow and derivative (wave speed):

```python
def greenshields_flow(self, rho: np.ndarray) -> np.ndarray:
    return rho * self.greenshields_velocity(rho)

def greenshields_dq_drho(self, rho: np.ndarray) -> np.ndarray:
    return self.vmax * (1 - 2 * rho / self.rho_max)
```

Explanation: `greenshields_flow` computes $q(\rho)=\rho v(\rho)$; `greenshields_dq_drho` computes the analytic derivative $dq/d\rho$ used to pick the upwind direction.

- Upwind PDE simulation loop (essential part):

```python
# inside TrafficPDEModel.simulate
for n in range(nt - 1):
    rho_curr = rho[n, :]
    dq_drho = self.greenshields_dq_drho(rho_curr)
    rho_new = rho_curr.copy()
    for i in range(1, nx - 1):
        if dq_drho[i] >= 0:
            drho_dx = (rho_curr[i] - rho_curr[i-1]) / dx
        else:
            drho_dx = (rho_curr[i+1] - rho_curr[i]) / dx
        rho_new[i] = rho_curr[i] - dq_drho[i] * drho_dx * dt
        rho_new[i] = np.clip(rho_new[i], 0, self.rho_max)
    rho_new[0] = inflow_density
    rho_new[-1] = outflow_density
    rho[n+1,:] = rho_new
```

Explanation:
- For each time step, the code computes local wave-speed `dq_drho[i]`.
- If `dq_drho[i] >= 0`, characteristic moves to the right — use backward difference.
- Else, move to the left — use forward difference.
- Update `rho` using the semi-discrete upwind update: `rho^{n+1}_i = rho^n_i - c_i * drho_dx * dt`, where `c_i = dq_drho[i]`.
- Physical bounds are enforced via `np.clip`.

### 4.2 `simulation.py` — glue & visualization

- `AreaTypeDetector.detect_area_type(location)`:

```python
# simulation.py snippet
for area_type, keywords in cls.KEYWORDS.items():
    if area_type != 'suburban':
        for keyword in keywords:
            if keyword in location_lower:
                return area_type
return 'suburban'
```

Explanation: Simple keyword search to decide the environment. Default falls back to `suburban`.

- `TrafficSimulation.run_simulation()` returns the canonical result dictionary:

```python
# simulation.py snippet
self.x_grid, self.time_array, self.rho_history = self.model.simulate(dx=dx, dt=dt, total_time=total_time)
final_density = self.rho_history[-1, :]
metrics = self.model.compute_final_metrics(final_density)
return { 'x_grid': self.x_grid, 'time_array': self.time_array, 'rho_history': self.rho_history, 'metrics': metrics, 'status': 'completed' }
```

Explanation: This function orchestrates model execution and computes final metrics used by the UI.

### 4.3 `app.py` — UI wiring

Key call sequence when the user clicks the `Predict` button:

```python
# app.py snippet
params = AreaTypeDetector.get_parameters(area_type)
sim = TrafficSimulation(location=params['location'], initial_density=params['initial_density'], vmax=params['vmax'], rho_max=params['rho_max'], road_length=params['road_length'], inflow=params['inflow'], outflow=params['outflow'])
results = sim.run_simulation(dx=0.1, dt=0.03, total_time=6.0)
# then display results['metrics'] and use sim.create_static_plot() / create_animated_plot()
```

Explanation: UI reads parameters, creates a `TrafficSimulation` instance, calls `run_simulation()`, and renders plots and metrics.

---

## 5. Where to change model formulas & parameters (quick pointers)

- Change Greenshields FD or use another fundamental diagram:
  - Edit `models/differential_equations.py` — replace `greenshields_velocity()` and `greenshields_flow()` with your desired formula.

- Change upwind scheme or replace with higher-order method:
  - Edit `TrafficPDEModel.simulate()` in `models/differential_equations.py`.

- Change area type defaults (initial densities, vmax, ranges):
  - Edit `AreaTypeDetector.PARAMETERS` in `simulation.py`.

- Expose `dx`, `dt`, `total_time` to UI:
  - Edit `app.py` to add user controls and pass values into `sim.run_simulation()`.

---

## 6. Example: Trace a single number from UI to math to code

1. User types `"Mumbai Highway"` in the `location` input.
2. `AreaTypeDetector.detect_area_type()` returns `'highway'`.
3. `AreaTypeDetector.get_parameters('highway')` samples `initial_density=30, vmax=90, rho_max=150, road_length=10, inflow=1200, outflow=1100`.
4. `TrafficSimulation` is created with those parameters; it instantiates `TrafficPDEModel`.
5. `TrafficPDEModel.simulate()` constructs an `x` grid and `t` grid and initializes `rho(t=0,x)=initial_density`.
6. At each time step, `dq_drho` is computed using `vmax` and `rho_max` and used in the upwind update; final metrics are computed and returned to UI.

---

## 7. Suggested additions (if you want richer documentation)

- Add a table-driven mapping of `AreaType` → default parameter ranges in the README (already in the consolidated file).
- Add small example JSON input → output examples for automated clients.
- Expose `dx/dt` in the UI for experimentation and append a stability hint (CFL condition guidance).

---

If you'd like, I can now:
- Add this file to the repository (done), or
- Run `python test_models.py` and report results, or
- Make `dx/dt/total_time` adjustable from the UI in `app.py`.

Which of these would you like next?