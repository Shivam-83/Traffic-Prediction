"""
Configuration and Constants for Traffic Prediction System
"""

# Simulation Parameters
SIMULATION_CONFIG = {
    'dx': 0.1,              # Spatial grid spacing (km)
    'dt': 0.03,             # Time step (hours)
    'total_time': 6.0,      # Total simulation time (hours)
}

# Area Type Characteristics
AREA_TYPES = {
    'highway': {
        'display_name': '🛣️ Highway',
        'keywords': ['highway', 'nh', 'expressway', 'freeway', 'interstate'],
        'initial_density_range': (20, 40),      # vehicles/km
        'vmax_range': (80, 100),                # km/h
        'rho_max': 150,                         # vehicles/km
        'flow_intensity': 'medium',             # high, medium, low
        'road_length_range': (5, 15),           # km
        'description': 'High-speed, long-distance roads with low density'
    },
    'urban': {
        'display_name': '🏙️ Urban',
        'keywords': ['city', 'market', 'downtown', 'center', 'main road', 'metro', 'urban'],
        'initial_density_range': (90, 110),     # vehicles/km
        'vmax_range': (35, 45),                 # km/h
        'rho_max': 200,                         # vehicles/km
        'flow_intensity': 'high',
        'road_length_range': (1, 3),            # km
        'description': 'Dense urban areas with low speeds and high traffic'
    },
    'suburban': {
        'display_name': '🏘️ Suburban',
        'keywords': [],                         # Default fallback
        'initial_density_range': (40, 60),      # vehicles/km
        'vmax_range': (50, 60),                 # km/h
        'rho_max': 180,                         # vehicles/km
        'flow_intensity': 'medium',
        'road_length_range': (3, 5),            # km
        'description': 'Medium-density suburban roads'
    },
    'rural': {
        'display_name': '🌄 Rural',
        'keywords': ['village', 'rural', 'colony', 'hamlet'],
        'initial_density_range': (10, 20),      # vehicles/km
        'vmax_range': (60, 80),                 # km/h
        'rho_max': 120,                         # vehicles/km
        'flow_intensity': 'low',
        'road_length_range': (5, 10),           # km
        'description': 'Low-density rural roads with high speeds'
    }
}

# Flow Intensity Rates
FLOW_RATES = {
    'high': {
        'inflow': 2000,      # vehicles/hour
        'outflow': 1800,     # vehicles/hour
        'description': 'Heavy traffic volume'
    },
    'medium': {
        'inflow': 1200,      # vehicles/hour
        'outflow': 1100,     # vehicles/hour
        'description': 'Moderate traffic volume'
    },
    'low': {
        'inflow': 600,       # vehicles/hour
        'outflow': 550,      # vehicles/hour
        'description': 'Light traffic volume'
    }
}

# Congestion Levels
CONGESTION_LEVELS = {
    'low': {
        'range': (0, 0.33),
        'emoji': '🟢',
        'color': 'green',
        'label': 'Low',
        'description': 'Free flow conditions'
    },
    'moderate': {
        'range': (0.33, 0.66),
        'emoji': '🟡',
        'color': 'yellow',
        'label': 'Moderate',
        'description': 'Congestion building up'
    },
    'high': {
        'range': (0.66, 1.0),
        'emoji': '🔴',
        'color': 'red',
        'label': 'High',
        'description': 'Heavy congestion'
    }
}

# Visualization Settings
VISUALIZATION_CONFIG = {
    'figure_size': (12, 6),
    'dpi': 100,
    'colormap': 'RdYlGn_r',     # Red for congestion, Green for free flow
    'animation_interval': 50,    # milliseconds
    'line_width': 2,
}

# Streamlit UI Configuration
UI_CONFIG = {
    'page_title': 'Traffic Flow Prediction',
    'page_icon': '🚗',
    'layout': 'wide',
    'sidebar_state': 'expanded',
}

# Default Messages
MESSAGES = {
    'welcome': "👋 Welcome to Traffic Flow Prediction!",
    'ready': '✅ Ready to predict traffic',
    'processing': '⏳ Running traffic simulation...',
    'success': '✅ Simulation completed successfully!',
    'error': '❌ An error occurred',
    'input_required': '⚠️ Please enter a location to proceed',
}

# Color Scheme
COLORS = {
    'primary': '#1f77b4',
    'success': '#2ecc71',
    'warning': '#f39c12',
    'danger': '#e74c3c',
    'info': '#3498db',
}
