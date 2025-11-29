"""
Traffic Flow Prediction using Differential Equation Models
Main Streamlit Application

This app predicts traffic flow using ODE and PDE (LWR Model) differential equations.
Users only need to input a location, and parameters are auto-generated based on area type.
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from io import BytesIO
import time
from simulation import TrafficSimulation, AreaTypeDetector


# Page configuration
st.set_page_config(
    page_title="Traffic Flow Prediction",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        color: #1f77b4;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 0.5em;
    }
    .subtitle {
        text-align: center;
        color: #555;
        font-size: 1.1em;
        margin-bottom: 1.5em;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        font-size: 1.1em;
        margin: 10px 0;
    }
    .metric-value {
        font-size: 1.8em;
        font-weight: bold;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Title and Description
st.markdown("""
    <div class="main-title">🚗 Traffic Flow Prediction using Differential Equation Models 🛣️</div>
    <div class="subtitle">Powered by ODE + PDE (LWR Model) with Greenshields Fundamental Diagram</div>
""", unsafe_allow_html=True)

st.divider()

# Initialize session state
if 'simulation_complete' not in st.session_state:
    st.session_state.simulation_complete = False
if 'sim_results' not in st.session_state:
    st.session_state.sim_results = None
if 'parameters' not in st.session_state:
    st.session_state.parameters = None


# Sidebar - Input Section
with st.sidebar:
    st.header("📍 Location Input")
    
    location = st.text_input(
        "Enter Location:",
        placeholder="e.g., 'Mumbai Highway', 'NYC Downtown', 'Rural Village Road'",
        help="The system will automatically detect area type and generate parameters"
    )
    
    # Detect area type
    if location.strip():
        area_type = AreaTypeDetector.detect_area_type(location)
        st.info(f"🔍 Detected Area Type: **{area_type.upper()}**")
        
        # Get auto-generated parameters
        params = AreaTypeDetector.get_parameters(area_type)
        
        st.markdown("### ⚙️ Auto-Generated Parameters")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Initial Density", f"{params['initial_density']:.1f} veh/km")
            st.metric("Max Velocity", f"{params['vmax']:.1f} km/h")
            st.metric("Road Length", f"{params['road_length']:.2f} km")
        
        with col2:
            st.metric("Max Capacity", f"{params['rho_max']} veh/km")
            st.metric("Inflow Rate", f"{params['inflow']:.0f} veh/h")
            st.metric("Outflow Rate", f"{params['outflow']:.0f} veh/h")
        
        st.session_state.parameters = params
        st.session_state.parameters['location'] = location
        st.session_state.parameters['area_type_detected'] = area_type
    
    st.divider()
    
    # Simulation button
    if location.strip():
        predict_button = st.button(
            "🚀 Predict Traffic",
            use_container_width=True,
            type="primary",
            key="predict_button"
        )
    else:
        st.warning("⚠️ Please enter a location to proceed")
        predict_button = False


# Main content area
if predict_button and st.session_state.parameters:
    params = st.session_state.parameters
    
    # Progress bar
    progress_placeholder = st.empty()
    status_placeholder = st.empty()
    
    try:
        # Initialize simulation
        sim = TrafficSimulation(
            location=params['location'],
            initial_density=params['initial_density'],
            vmax=params['vmax'],
            rho_max=params['rho_max'],
            road_length=params['road_length'],
            inflow=params['inflow'],
            outflow=params['outflow']
        )
        
        # Run simulation with progress
        with progress_placeholder.container():
            progress_bar = st.progress(0)
            status_placeholder.info("⏳ Running traffic simulation...")
        
        # Simulate
        sim_results = sim.run_simulation(dx=0.1, dt=0.03, total_time=6.0)
        
        progress_bar.progress(100)
        status_placeholder.success("✅ Simulation completed successfully!")
        
        st.session_state.simulation_complete = True
        st.session_state.sim_results = {
            'simulation': sim,
            'results': sim_results,
            'parameters': params
        }
        
        time.sleep(1)
        progress_placeholder.empty()
        status_placeholder.empty()
        
    except Exception as e:
        st.error(f"❌ Simulation failed: {str(e)}")
        st.session_state.simulation_complete = False


# Display results
if st.session_state.simulation_complete and st.session_state.sim_results:
    
    sim_data = st.session_state.sim_results
    sim = sim_data['simulation']
    results = sim_data['results']
    metrics = results['metrics']
    
    st.divider()
    st.header("📊 Simulation Results")
    
    # Key Metrics - Row 1
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "🚗 Predicted Density",
            f"{metrics['avg_density']:.1f} veh/km",
            f"Max: {metrics['max_density']:.1f} veh/km"
        )
    
    with col2:
        st.metric(
            "💨 Predicted Speed",
            f"{metrics['avg_velocity']:.1f} km/h",
            help="Average traffic speed on the road"
        )
    
    with col3:
        st.metric(
            "🚦 Predicted Flow",
            f"{metrics['avg_flow']:.0f} veh/h",
            help="Number of vehicles passing per hour"
        )
    
    # Congestion Level
    congestion_level = sim.get_congestion_level(metrics['congestion_index'])
    st.divider()
    
    col_cong1, col_cong2 = st.columns([1, 1])
    
    with col_cong1:
        st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        color: white; padding: 30px; border-radius: 10px; text-align: center;">
                <div style="font-size: 1.3em; margin-bottom: 10px;">🚨 Congestion Index</div>
                <div style="font-size: 2.5em; font-weight: bold; margin-bottom: 10px;">
                    {metrics['congestion_index']:.2%}
                </div>
                <div style="font-size: 1.5em; font-weight: bold;">
                    {congestion_level}
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with col_cong2:
        # Congestion gauge
        fig_gauge, ax = plt.subplots(figsize=(5, 3), subplot_kw=dict(projection='polar'))
        
        theta = np.linspace(0, np.pi, 100)
        r = np.ones(100)
        
        # Background colors for gauge
        congestion_val = metrics['congestion_index']
        ax.barh(0, np.pi * (1 - congestion_val), color='green', alpha=0.6, height=1)
        ax.barh(0, np.pi * congestion_val, left=np.pi * (1 - congestion_val), 
               color='red', alpha=0.6, height=1)
        
        # Needle
        needle_angle = np.pi * (1 - congestion_val)
        ax.plot([needle_angle, needle_angle], [0, 1], 'k-', linewidth=3)
        
        ax.set_ylim(0, 1)
        ax.set_theta_offset(np.pi)
        ax.set_theta_direction(-1)
        ax.axis('off')
        
        st.pyplot(fig_gauge, use_container_width=True)
        plt.close(fig_gauge)
    
    st.divider()
    
    # Animated Plot
    st.subheader("🎬 Traffic Density Animation")
    
    try:
        # Create animated plot
        fig_anim, anim = sim.create_animated_plot()
        
        # Display animation in Streamlit
        st.pyplot(fig_anim, use_container_width=True)
        st.caption("This animation shows how traffic density evolves over time along the road")
        
        plt.close(fig_anim)
    except Exception as e:
        st.error(f"Could not generate animation: {e}")
    
    st.divider()
    
    # Static Results Plot
    st.subheader("📈 Static Analysis")
    
    try:
        fig_static = sim.create_static_plot()
        st.pyplot(fig_static, use_container_width=True)
        st.caption("Top: Final density distribution | Bottom: Density evolution heatmap")
        
        # Download button for plot
        img_bytes = sim.get_plot_as_bytes(fig_static)
        st.download_button(
            label="📥 Download Final Graph (PNG)",
            data=img_bytes,
            file_name=f"traffic_prediction_{params['area_type_detected']}.png",
            mime="image/png"
        )
        
        plt.close(fig_static)
    except Exception as e:
        st.error(f"Could not generate static plot: {e}")
    
    st.divider()
    
    # Detailed Metrics Table
    st.subheader("📋 Detailed Metrics")
    
    metrics_table = {
        "Metric": [
            "Location",
            "Area Type",
            "Initial Density",
            "Road Length",
            "Max Velocity",
            "Max Capacity",
            "Average Density",
            "Max Density",
            "Average Speed",
            "Average Flow",
            "Congestion Index"
        ],
        "Value": [
            params['location'],
            params['area_type_detected'].upper(),
            f"{params['initial_density']:.1f} veh/km",
            f"{params['road_length']:.2f} km",
            f"{params['vmax']:.1f} km/h",
            f"{params['rho_max']} veh/km",
            f"{metrics['avg_density']:.1f} veh/km",
            f"{metrics['max_density']:.1f} veh/km",
            f"{metrics['avg_velocity']:.1f} km/h",
            f"{metrics['avg_flow']:.0f} veh/h",
            f"{metrics['congestion_index']:.2%}"
        ]
    }
    
    st.dataframe(metrics_table, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Information Section
    with st.expander("ℹ️ About This Model"):
        st.markdown("""
        ### Mathematical Models Used
        
        **ODE Model:**
        - Differential equation: dN/dt = λ - μ
        - Where: N = number of vehicles, λ = inflow, μ = outflow
        - Density: ρ(t) = N(t) / L
        
        **PDE (LWR Model):**
        - Conservation of vehicles: ∂ρ/∂t + ∂q/∂x = 0
        - Greenshields fundamental diagram: v(ρ) = vmax × (1 - ρ/ρmax)
        - Flow rate: q(ρ) = ρ × v(ρ)
        
        **Numerical Method:**
        - Finite difference scheme with upwind discretization
        - Spatial resolution (dx): 0.1 km
        - Time step (dt): 0.03 hours
        - Total simulation time: 6 hours
        
        **Area Type Detection:**
        The system automatically detects whether the location is:
        - **Highway**: High speed, low density, long distances
        - **Urban**: Low speed, high density, short distances
        - **Suburban**: Medium parameters
        - **Rural**: Low traffic volume, low density
        """)
    
    with st.expander("🔍 Model Limitations & Assumptions"):
        st.markdown("""
        - Single-lane road approximation
        - Homogeneous traffic (no vehicle type differences)
        - No accidents, incidents, or external disruptions
        - Constant inflow and outflow rates
        - Simplified Greenshields fundamental diagram
        - No ramp effects or merges
        - Discrete spatial-temporal grid simulation
        """)

else:
    # Initial guidance
    st.info("""
    👋 **Welcome to Traffic Flow Prediction!**
    
    This application uses **differential equation models** (ODE + PDE) to predict traffic flow.
    
    **How to use:**
    1. Enter a location in the sidebar (e.g., "Mumbai Highway", "NYC Downtown", "Village Road")
    2. The system automatically detects the area type and generates parameters
    3. Click "Predict Traffic" to run the simulation
    4. View animated traffic density evolution and predictions
    5. Download results as PNG
    
    **Features:**
    - 🤖 Automatic area type detection
    - 📊 Animated traffic visualization
    - 🔬 Physics-based differential equation models
    - 📈 Detailed traffic metrics and analysis
    - 💾 Download prediction graphs
    """)

# Footer
st.divider()
st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9em;">
    🚗 Traffic Prediction Engine | Powered by Differential Equations | 2024
    </div>
""", unsafe_allow_html=True)
