"""
Unit Tests for Traffic Prediction Models
Test ODE and PDE implementations
"""

import numpy as np
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from models.differential_equations import TrafficODEModel, TrafficPDEModel
from simulation import TrafficSimulation, AreaTypeDetector


def test_ode_model():
    """Test ODE model basic functionality."""
    print("Testing ODE Model...")
    
    model = TrafficODEModel(
        initial_density=50,
        vmax=60,
        rho_max=150,
        road_length=10,
        inflow=1000,
        outflow=900
    )
    
    # Test at different times
    for t in [0, 1, 3, 6]:
        rho, flow, velocity = model.compute_flow(t)
        
        assert rho >= 0, f"Density should be non-negative at t={t}"
        assert flow >= 0, f"Flow should be non-negative at t={t}"
        assert 0 <= velocity <= 60, f"Velocity should be in [0, vmax] at t={t}"
        
        print(f"  t={t}h: ρ={rho:.2f} veh/km, q={flow:.2f} veh/h, v={velocity:.2f} km/h ✓")
    
    print("✅ ODE Model test passed!\n")


def test_pde_model():
    """Test PDE model basic functionality."""
    print("Testing PDE Model...")
    
    model = TrafficPDEModel(
        initial_density=60,
        vmax=70,
        rho_max=150,
        road_length=10,
        inflow=1200,
        outflow=1100
    )
    
    # Test Greenshields velocity
    rho_test = np.array([0, 50, 75, 150])
    vel = model.greenshields_velocity(rho_test)
    
    assert len(vel) == len(rho_test), "Velocity array length mismatch"
    assert np.all(vel >= 0), "All velocities should be non-negative"
    assert vel[0] == 70, "Max velocity should be vmax at ρ=0"
    assert vel[-1] == 0, "Velocity should be 0 at ρ=ρmax"
    print(f"  Greenshields test: ✓")
    
    # Test flow
    flow = model.greenshields_flow(rho_test)
    assert len(flow) == len(rho_test), "Flow array length mismatch"
    assert np.all(flow >= 0), "All flows should be non-negative"
    print(f"  Flow calculation: ✓")
    
    # Test wave speed
    dq_drho = model.greenshields_dq_drho(rho_test)
    assert len(dq_drho) == len(rho_test), "Wave speed array length mismatch"
    assert dq_drho[0] == 70, "Wave speed should be vmax at ρ=0"
    assert dq_drho[-1] == -70, "Wave speed should be -vmax at ρ=ρmax"
    print(f"  Wave speed calculation: ✓")
    
    # Test simulation
    x, t, rho = model.simulate(dx=0.1, dt=0.03, total_time=1.0)
    
    assert len(x) > 0, "Spatial grid should not be empty"
    assert len(t) > 0, "Time array should not be empty"
    assert rho.shape[0] == len(t), "Density history time dimension mismatch"
    assert rho.shape[1] == len(x), "Density history spatial dimension mismatch"
    assert np.all(rho >= 0), "All densities should be non-negative"
    assert np.all(rho <= 150 * 1.1), "Densities should not exceed capacity significantly"
    print(f"  Simulation: x shape {x.shape}, t shape {t.shape}, ρ shape {rho.shape} ✓")
    
    # Test final metrics
    final_rho = rho[-1, :]
    metrics = model.compute_final_metrics(final_rho)
    
    assert 'avg_density' in metrics, "Missing avg_density metric"
    assert 'max_density' in metrics, "Missing max_density metric"
    assert 'avg_velocity' in metrics, "Missing avg_velocity metric"
    assert 'avg_flow' in metrics, "Missing avg_flow metric"
    assert 'congestion_index' in metrics, "Missing congestion_index metric"
    assert 0 <= metrics['congestion_index'] <= 1, "Congestion index out of range"
    print(f"  Final metrics: {metrics} ✓")
    
    print("✅ PDE Model test passed!\n")


def test_area_type_detection():
    """Test area type detection."""
    print("Testing Area Type Detection...")
    
    test_cases = [
        ("Mumbai Highway", "highway"),
        ("NYC Downtown", "urban"),
        ("Village Road", "rural"),
        ("Bangalore Suburbs", "suburban"),
        ("NH1 Expressway", "highway"),
        ("City Market", "urban"),
        ("Rural Colony", "rural"),
    ]
    
    for location, expected in test_cases:
        detected = AreaTypeDetector.detect_area_type(location)
        assert detected == expected, f"Expected {expected}, got {detected} for '{location}'"
        print(f"  '{location}' → {detected} ✓")
    
    print("✅ Area Type Detection test passed!\n")


def test_parameter_generation():
    """Test parameter generation for different area types."""
    print("Testing Parameter Generation...")
    
    for area_type in ['highway', 'urban', 'suburban', 'rural']:
        params = AreaTypeDetector.get_parameters(area_type)
        
        assert 'initial_density' in params
        assert 'vmax' in params
        assert 'rho_max' in params
        assert 'inflow' in params
        assert 'outflow' in params
        assert 'road_length' in params
        assert 'area_type' in params
        
        # Check reasonable ranges
        assert params['initial_density'] > 0, "Initial density should be positive"
        assert params['vmax'] > 0, "vmax should be positive"
        assert params['rho_max'] > 0, "rho_max should be positive"
        assert params['inflow'] > 0, "Inflow should be positive"
        assert params['outflow'] > 0, "Outflow should be positive"
        assert params['road_length'] > 0, "Road length should be positive"
        
        print(f"  {area_type}: ρ₀={params['initial_density']:.1f}, " 
              f"vmax={params['vmax']:.1f}, L={params['road_length']:.2f} ✓")
    
    print("✅ Parameter Generation test passed!\n")


def test_simulation():
    """Test full simulation workflow."""
    print("Testing Full Simulation...")
    
    sim = TrafficSimulation(
        location="Test Highway",
        initial_density=30,
        vmax=80,
        rho_max=150,
        road_length=10,
        inflow=1200,
        outflow=1100
    )
    
    results = sim.run_simulation(dx=0.1, dt=0.03, total_time=2.0)
    
    assert results['status'] == 'completed', "Simulation should complete"
    assert 'metrics' in results, "Results should contain metrics"
    assert 'x_grid' in results, "Results should contain x_grid"
    assert 'time_array' in results, "Results should contain time_array"
    assert 'rho_history' in results, "Results should contain rho_history"
    
    metrics = results['metrics']
    assert metrics['congestion_index'] >= 0 and metrics['congestion_index'] <= 1
    
    # Test congestion level classification
    for ci in [0.1, 0.5, 0.9]:
        level = sim.get_congestion_level(ci)
        assert level in ["Low 🟢", "Moderate 🟡", "High 🔴"], f"Invalid congestion level: {level}"
    
    print(f"  Simulation completed: {len(results['time_array'])} time steps")
    print(f"  Metrics: {metrics}")
    print(f"  Congestion classification: ✓")
    
    print("✅ Full Simulation test passed!\n")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("🧪 Running Traffic Prediction Model Tests")
    print("=" * 60)
    print()
    
    try:
        test_ode_model()
        test_pde_model()
        test_area_type_detection()
        test_parameter_generation()
        test_simulation()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
