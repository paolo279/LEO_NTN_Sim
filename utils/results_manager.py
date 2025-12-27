import os
import csv
import shutil
import yaml
from datetime import datetime

class ResultsManager:
    def __init__(self, config_path, scenario_name):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.scenario_name = scenario_name
        
        # Create results directory
        self.base_dir = os.path.join("results", f"{self.scenario_name}_{self.timestamp}")
        self.plots_dir = os.path.join(self.base_dir, "plots")
        os.makedirs(self.plots_dir, exist_ok=True)
        
        # Files
        self.metrics_file = os.path.join(self.base_dir, "metrics.csv")
        self.events_file = os.path.join(self.base_dir, "events.csv")
        self.log_file = os.path.join(self.base_dir, "simulation_log.txt")
        
        # Save config copy
        if config_path and os.path.exists(config_path):
            shutil.copy(config_path, os.path.join(self.base_dir, "config_snapshot.yaml"))
            
        # Initialize CSVs
        self._init_csvs()
        
    def _init_csvs(self):
        with open(self.metrics_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Time', 'User_ID', 'Lat', 'Lon', 'Sat_ID', 'Sat_El', 'Sat_Az', 'SNR_dB', 'Throughput_Mbps', 'BW_MHz', 'Assigned_RBs', 'CQI'])
            
        with open(self.events_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Time', 'User_ID', 'Event_Type', 'Details'])

    def log_metric(self, time_iso, user, sat_id, sat_el, sat_az, snr, throughput, bw, rbs=0, cqi=0):
        with open(self.metrics_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([time_iso, user.id, user.lat, user.lon, sat_id, 
                             f"{sat_el:.2f}", f"{sat_az:.2f}", f"{snr:.2f}", 
                             f"{throughput:.2f}", f"{bw:.2f}", rbs, cqi])

    def log_event(self, time_iso, user_id, event_type, details):
        with open(self.events_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([time_iso, user_id, event_type, details])
            
    def log_text(self, message):
        # Print to console AND file
        print(message)
        with open(self.log_file, 'a') as f:
            f.write(message + "\n")
            
    def get_results_dir(self):
        return self.base_dir
