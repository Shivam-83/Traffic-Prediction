"""
Differential Equations Models for Traffic Flow Prediction
Implements ODE and PDE (LWR Model) with Greenshields fundamental diagram
"""

import numpy as np
from typing import Tuple, Dict, List


class TrafficODEModel:
    """
    Simple ODE model for traffic density evolution.
    
    dN/dt = λ - μ
    ρ(t) = N(t) / L
    
    where:
    - N: number of vehicles
    - λ: inflow rate
    - μ: outflow rate
    - ρ: density (vehicles/km)
    - L: road length
    """
    
    def __init__(self, initial_density: float, vmax: float, rho_max: float, 
                 road_length: float, inflow: float, outflow: float):
        """
        Initialize ODE model parameters.
        
        Args:
            initial_density: Initial traffic density (vehicles/km)
            vmax: Maximum velocity (km/h)
            rho_max: Maximum density (vehicles/km)
            road_length: Length of road segment (km)
            inflow: Inflow rate (vehicles/h)
            outflow: Outflow rate (vehicles/h)
        """
        self.initial_density = initial_density
        self.vmax = vmax
        self.rho_max = rho_max
        self.road_length = road_length
        self.inflow = inflow
        self.outflow = outflow
        
        # Convert density to number of vehicles
        self.N0 = initial_density * road_length
    
    def compute_flow(self, time: float) -> Tuple[float, float, float]:
        """
        Compute traffic state at given time using ODE solution.
        
        Returns:
            (density, flow, speed)
        """
        # dN/dt = λ - μ → N(t) = N0 + (λ - μ) * t
        delta = self.inflow - self.outflow
        N_t = self.N0 + delta * time
        
        # Ensure non-negative vehicle count
        N_t = max(0, N_t)
        
        # Density
        rho = N_t / self.road_length
        
        # Greenshields model: v(ρ) = vmax * (1 - ρ / ρmax)
        velocity = self.vmax * max(0, (1 - rho / self.rho_max))
        
        # Flow: q = ρ * v
        flow = rho * velocity
        
        return rho, flow, velocity


class TrafficPDEModel:
    """
    PDE-based LWR (Lighthill-Whitham-Richards) model using Greenshields fundamental diagram.
    
    Fundamental equation:
    ∂ρ/∂t + ∂q/∂x = 0
    
    where q(ρ) = ρ * v(ρ) = ρ * vmax * (1 - ρ / ρmax)
    
    Greenshields model:
    v(ρ) = vmax * (1 - ρ / ρmax)
    dq/dρ = vmax - 2 * vmax * (ρ / ρmax)
    
    Rewritten as:
    ∂ρ/∂t + dq/dρ * ∂ρ/∂x = 0
    """
    
    def __init__(self, initial_density: float, vmax: float, rho_max: float,
                 road_length: float, inflow: float, outflow: float):
        """
        Initialize PDE model parameters.
        """
        self.initial_density = initial_density
        self.vmax = vmax
        self.rho_max = rho_max
        self.road_length = road_length
        self.inflow = inflow
        self.outflow = outflow
    
    def greenshields_velocity(self, rho: np.ndarray) -> np.ndarray:
        """
        Greenshields fundamental diagram: v(ρ) = vmax * (1 - ρ / ρmax)
        
        Args:
            rho: Density array (vehicles/km)
            
        Returns:
            Velocity array (km/h)
        """
        return self.vmax * np.maximum(0, 1 - rho / self.rho_max)
    
    def greenshields_flow(self, rho: np.ndarray) -> np.ndarray:
        """
        Flow rate using Greenshields: q(ρ) = ρ * v(ρ)
        
        Args:
            rho: Density array
            
        Returns:
            Flow array (vehicles/h)
        """
        return rho * self.greenshields_velocity(rho)
    
    def greenshields_dq_drho(self, rho: np.ndarray) -> np.ndarray:
        """
        Derivative of flow w.r.t. density: dq/dρ = vmax - 2*vmax*(ρ/ρmax)
        
        This is the wave speed in the LWR model.
        
        Args:
            rho: Density array
            
        Returns:
            Wave speed array (km/h)
        """
        return self.vmax * (1 - 2 * rho / self.rho_max)
    
    def simulate(self, dx: float = 0.1, dt: float = 0.03, 
                 total_time: float = 6.0) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Simulate traffic density evolution using finite differences.
        
        Upwind scheme for ∂ρ/∂t + dq/dρ * ∂ρ/∂x = 0
        
        Args:
            dx: Spatial grid spacing (km)
            dt: Time step (hours)
            total_time: Total simulation time (hours)
            
        Returns:
            (x_grid, time_array, rho_history)
            - x_grid: Spatial positions (km)
            - time_array: Time steps (hours)
            - rho_history: Density at each (x, t) - shape: (len(time_array), len(x_grid))
        """
        # Spatial domain
        x = np.arange(0, self.road_length + dx, dx)
        nx = len(x)
        
        # Time domain
        nt = int(total_time / dt) + 1
        time = np.linspace(0, total_time, nt)
        
        # Initialize density field
        rho = np.ones((nt, nx)) * self.initial_density
        
        # Boundary conditions and initial conditions
        # Left boundary: inflow
        inflow_density = self.inflow / (self.vmax * 3.6)  # Convert to vehicles/km
        inflow_density = min(inflow_density, self.rho_max * 0.8)
        
        # Right boundary: outflow
        outflow_density = self.outflow / (self.vmax * 3.6)
        outflow_density = min(outflow_density, self.rho_max * 0.8)
        
        # Time stepping using upwind finite difference
        for n in range(nt - 1):
            rho_curr = rho[n, :]
            
            # Compute wave speeds
            dq_drho = self.greenshields_dq_drho(rho_curr)
            
            # Upwind scheme
            rho_new = rho_curr.copy()
            
            for i in range(1, nx - 1):
                # Upwind difference based on wave speed sign
                if dq_drho[i] >= 0:
                    # Wave moving right: use backward difference
                    drho_dx = (rho_curr[i] - rho_curr[i - 1]) / dx
                else:
                    # Wave moving left: use forward difference
                    drho_dx = (rho_curr[i + 1] - rho_curr[i]) / dx
                
                rho_new[i] = rho_curr[i] - dq_drho[i] * drho_dx * dt
                
                # Enforce physical bounds
                rho_new[i] = np.clip(rho_new[i], 0, self.rho_max)
            
            # Boundary conditions
            rho_new[0] = inflow_density  # Left boundary
            rho_new[-1] = outflow_density  # Right boundary
            
            rho[n + 1, :] = rho_new
        
        return x, time, rho
    
    def compute_final_metrics(self, rho_final: np.ndarray) -> Dict[str, float]:
        """
        Compute final traffic metrics from density distribution.
        
        Args:
            rho_final: Final density array along the road
            
        Returns:
            Dictionary with metrics
        """
        avg_density = np.mean(rho_final)
        max_density = np.max(rho_final)
        
        avg_velocity = np.mean(self.greenshields_velocity(rho_final))
        avg_flow = np.mean(self.greenshields_flow(rho_final))
        
        # Congestion index: 0 to 1
        congestion_index = min(1.0, max_density / self.rho_max)
        
        return {
            "avg_density": avg_density,
            "max_density": max_density,
            "avg_velocity": avg_velocity,
            "avg_flow": avg_flow,
            "congestion_index": congestion_index
        }
