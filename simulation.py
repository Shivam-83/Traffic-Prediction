"""
Traffic Flow Simulation Module
Handles simulation execution, animation, and result generation
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import io
from typing import Tuple, Dict, Tuple as Tup
from models.differential_equations import TrafficPDEModel


class TrafficSimulation:
    """Manages traffic flow simulation and visualization."""
    
    def __init__(self, location: str, initial_density: float, vmax: float,
                 rho_max: float, road_length: float, inflow: float, outflow: float):
        """
        Initialize simulation.
        
        Args:
            location: Location name
            initial_density: Initial traffic density (vehicles/km)
            vmax: Maximum velocity (km/h)
            rho_max: Maximum density (vehicles/km)
            road_length: Road length (km)
            inflow: Inflow rate (vehicles/h)
            outflow: Outflow rate (vehicles/h)
        """
        self.location = location
        self.initial_density = initial_density
        self.vmax = vmax
        self.rho_max = rho_max
        self.road_length = road_length
        self.inflow = inflow
        self.outflow = outflow
        
        self.model = TrafficPDEModel(
            initial_density, vmax, rho_max, road_length, inflow, outflow
        )
        
        self.x_grid = None
        self.time_array = None
        self.rho_history = None
    
    def run_simulation(self, dx: float = 0.1, dt: float = 0.03, 
                      total_time: float = 6.0) -> Dict:
        """
        Execute traffic simulation.
        
        Args:
            dx: Spatial grid spacing (km)
            dt: Time step (hours)
            total_time: Total simulation time (hours)
            
        Returns:
            Dictionary with simulation results
        """
        # Run PDE simulation
        self.x_grid, self.time_array, self.rho_history = self.model.simulate(
            dx=dx, dt=dt, total_time=total_time
        )
        
        # Get final metrics
        final_density = self.rho_history[-1, :]
        metrics = self.model.compute_final_metrics(final_density)
        
        return {
            "x_grid": self.x_grid,
            "time_array": self.time_array,
            "rho_history": self.rho_history,
            "metrics": metrics,
            "status": "completed"
        }
    
    def get_congestion_level(self, congestion_index: float) -> str:
        """
        Classify congestion level.
        
        Args:
            congestion_index: Congestion index (0-1)
            
        Returns:
            Congestion level string
        """
        if congestion_index < 0.33:
            return "Low 🟢"
        elif congestion_index < 0.66:
            return "Moderate 🟡"
        else:
            return "High 🔴"
    
    def create_animated_plot(self) -> plt.Figure:
        """
        Create animated density plot showing traffic evolution.
        
        Returns:
            Matplotlib figure with animation
        """
        if self.rho_history is None:
            raise ValueError("Run simulation first")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Color normalization
        vmin, vmax = 0, self.rho_max
        norm = Normalize(vmin=vmin, vmax=vmax)
        cmap = plt.cm.RdYlGn_r  # Red for congestion, Green for free flow
        
        line, = ax.plot([], [], lw=2)
        
        ax.set_xlim(0, self.road_length)
        ax.set_ylim(0, self.rho_max * 1.1)
        ax.set_xlabel("Road Position (km)", fontsize=12)
        ax.set_ylabel("Density (vehicles/km)", fontsize=12)
        ax.set_title(f"🚗 Traffic Density Evolution - {self.location}", fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Add colorbar
        sm = ScalarMappable(cmap=cmap, norm=norm)
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax)
        cbar.set_label("Density Level", fontsize=11)
        
        time_text = ax.text(0.02, 0.95, '', transform=ax.transAxes,
                           fontsize=11, verticalalignment='top',
                           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        def animate(frame):
            """Animation function."""
            rho = self.rho_history[frame, :]
            line.set_data(self.x_grid, rho)
            
            # Color line based on density
            colors = cmap(norm(rho))
            segments = []
            for i in range(len(self.x_grid) - 1):
                lw = np.interp(rho[i], [0, self.rho_max], [1, 4])
                ax.plot(self.x_grid[i:i+2], rho[i:i+2], 
                       color=colors[i], lw=lw, alpha=0.8)
            
            time_val = self.time_array[frame]
            time_text.set_text(f'Time: {time_val:.2f} hours\nAvg Density: {np.mean(rho):.1f} veh/km')
            
            return line, time_text
        
        anim = animation.FuncAnimation(
            fig, animate, frames=len(self.time_array),
            interval=50, blit=True, repeat=True
        )
        
        plt.tight_layout()
        return fig, anim
    
    def create_static_plot(self) -> plt.Figure:
        """
        Create static final density plot.
        
        Returns:
            Matplotlib figure
        """
        if self.rho_history is None:
            raise ValueError("Run simulation first")
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        final_density = self.rho_history[-1, :]
        
        # Plot 1: Final density distribution
        ax1.fill_between(self.x_grid, final_density, alpha=0.6, color='steelblue', label='Density')
        ax1.plot(self.x_grid, final_density, 'b-', linewidth=2)
        ax1.set_xlabel("Road Position (km)", fontsize=11)
        ax1.set_ylabel("Density (vehicles/km)", fontsize=11)
        ax1.set_title(f"📍 Final Traffic Density Distribution - {self.location}", 
                     fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=self.rho_max, color='r', linestyle='--', alpha=0.5, label='Capacity')
        ax1.legend()
        
        # Plot 2: Density evolution over time (heatmap-like)
        im = ax2.contourf(self.x_grid, self.time_array, self.rho_history, 
                         levels=20, cmap='RdYlGn_r', vmin=0, vmax=self.rho_max)
        ax2.set_xlabel("Road Position (km)", fontsize=11)
        ax2.set_ylabel("Time (hours)", fontsize=11)
        ax2.set_title("📊 Density Evolution Over Time", fontsize=12, fontweight='bold')
        cbar = plt.colorbar(im, ax=ax2)
        cbar.set_label("Density (vehicles/km)", fontsize=10)
        
        plt.tight_layout()
        return fig
    
    def get_plot_as_bytes(self, fig: plt.Figure) -> bytes:
        """
        Convert matplotlib figure to bytes for download.
        
        Args:
            fig: Matplotlib figure
            
        Returns:
            PNG bytes
        """
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        return buf.getvalue()


class AreaTypeDetector:
    """Detects area type from location text and provides parameters."""
    
    KEYWORDS = {
        'highway': ['highway', 'nh', 'expressway', 'freeway', 'interstate'],
        'urban': ['city', 'market', 'downtown', 'center', 'main road', 'downtown', 'metro', 'urban'],
        'rural': ['village', 'rural', 'colony', 'hamlet'],
        'suburban': []
    }
    
    PARAMETERS = {
        'urban': {
            'initial_density': (90, 110),
            'vmax': (35, 45),
            'rho_max': 200,
            'inflow': 'high',
            'outflow': 'high',
            'road_length': (1, 3)
        },
        'highway': {
            'initial_density': (20, 40),
            'vmax': (80, 100),
            'rho_max': 150,
            'inflow': 'medium',
            'outflow': 'medium',
            'road_length': (5, 15)
        },
        'suburban': {
            'initial_density': (40, 60),
            'vmax': (50, 60),
            'rho_max': 180,
            'inflow': 'medium',
            'outflow': 'medium',
            'road_length': (3, 5)
        },
        'rural': {
            'initial_density': (10, 20),
            'vmax': (60, 80),
            'rho_max': 120,
            'inflow': 'low',
            'outflow': 'low',
            'road_length': (5, 10)
        }
    }
    
    FLOW_RATES = {
        'high': {'inflow': 2000, 'outflow': 1800},
        'medium': {'inflow': 1200, 'outflow': 1100},
        'low': {'inflow': 600, 'outflow': 550}
    }
    
    @classmethod
    def detect_area_type(cls, location: str) -> str:
        """
        Detect area type from location text.
        
        Args:
            location: Location string
            
        Returns:
            Area type: 'highway', 'urban', 'rural', or 'suburban'
        """
        location_lower = location.lower()
        
        for area_type, keywords in cls.KEYWORDS.items():
            if area_type != 'suburban':  # Skip default case
                for keyword in keywords:
                    if keyword in location_lower:
                        return area_type
        
        return 'suburban'  # Default
    
    @classmethod
    def get_parameters(cls, area_type: str) -> Dict:
        """
        Get auto-generated parameters for area type.
        
        Args:
            area_type: Area type
            
        Returns:
            Dictionary of parameters
        """
        if area_type not in cls.PARAMETERS:
            area_type = 'suburban'
        
        params = cls.PARAMETERS[area_type].copy()
        
        # Generate random values within ranges
        initial_density = np.random.uniform(*params['initial_density'])
        vmax = np.random.uniform(*params['vmax'])
        road_length = np.random.uniform(*params['road_length'])
        
        # Get flow rates
        flow_key = params['inflow'].lower()
        flows = cls.FLOW_RATES[flow_key]
        
        return {
            'initial_density': initial_density,
            'vmax': vmax,
            'rho_max': params['rho_max'],
            'inflow': flows['inflow'],
            'outflow': flows['outflow'],
            'road_length': road_length,
            'area_type': area_type
        }
