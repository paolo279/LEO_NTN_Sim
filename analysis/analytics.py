import pandas as pd
import matplotlib.pyplot as plt
import os

class AnalyticsEngine:
    def __init__(self, results_dir):
        self.results_dir = results_dir
        self.metrics_path = os.path.join(results_dir, "metrics.csv")
        self.plots_dir = os.path.join(results_dir, "plots")
        
    def generate_report(self):
        print("Generating Analysis Report...")
        if not os.path.exists(self.metrics_path):
            print("No metrics data found.")
            return

        df = pd.read_csv(self.metrics_path)
        if df.empty:
            print("Metrics data is empty.")
            return
            
        # Ensure Time is datetime
        df['Time'] = pd.to_datetime(df['Time'])
        
        # 1. SNR vs Time per User
        self.plot_metric_over_time(df, 'SNR_dB', 'SNR Evolution', 'SNR (dB)')
        
        # 2. Throughput vs Time per User
        self.plot_metric_over_time(df, 'Throughput_Mbps', 'Throughput Evolution', 'Rate (Mbps)')
        
        # 3. Satellite Connectivity Gantt (Simplified)
        self.plot_connectivity_gantt(df)
        
        print(f"Plots saved in {self.plots_dir}")

    def plot_metric_over_time(self, df, column, title, ylabel):
        plt.figure(figsize=(10, 6))
        for uid, group in df.groupby('User_ID'):
            plt.plot(group['Time'], group[column], label=f'User {uid}', marker='.', markersize=2)
        
        plt.title(title)
        plt.xlabel('Time')
        plt.ylabel(ylabel)
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(self.plots_dir, f"{column}_time.png"))
        plt.close()

    def plot_connectivity_gantt(self, df):
        # Scatter plot where Y is Sat_ID and X is Time, colored by User
        plt.figure(figsize=(12, 6))
        for uid, group in df.groupby('User_ID'):
            plt.scatter(group['Time'], group['Sat_ID'], label=f'User {uid}', s=10)
            
        plt.title("Satellite Connectivity")
        plt.xlabel('Time')
        plt.ylabel('Satellite ID')
        plt.legend()
        plt.grid(True, axis='x')
        plt.tight_layout()
        plt.savefig(os.path.join(self.plots_dir, "connectivity_gantt.png"))
        plt.close()
