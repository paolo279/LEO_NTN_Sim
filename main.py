import yaml
from core.engine import SimulationEngine
import os
import argparse

def load_config(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with open(path, 'r') as f:
        return yaml.safe_load(f)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Leo NTN Simulator")
    # Default path relative to script location
    default_config = os.path.join(os.path.dirname(__file__), "config", "config.yaml")
    parser.add_argument("--config", type=str, default=default_config, help="Path to the configuration YAML file")
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    
    print(f"Loading configuration from: {config_path}")
    config = load_config(config_path)
    
    print("Initializing Engine...")
    sim = SimulationEngine(config, config_path)
    
    print("Running Simulation...")
    sim.run()
    
    print("Simulation Complete.")
