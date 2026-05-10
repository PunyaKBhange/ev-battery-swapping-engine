import os
import pandas as pd
import matplotlib.pyplot as plt
from typing import List
from src.simulation import Simulation
from src.vehicle import Vehicle
from src.config import CHARGERS_COUNT
from src.logger_config import setup_logger

logger = setup_logger(__name__)

def plot_metrics(df: pd.DataFrame, completed_vehicles: List[Vehicle], output_dir: str = "output") -> None:
    """
    Generates and saves professional visualizations for the simulation metrics.
    
    Args:
        df (pd.DataFrame): DataFrame containing time-series metrics.
        completed_vehicles (List[Vehicle]): List of vehicles that completed swaps.
        output_dir (str): Directory to save the plots.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Set professional style
    plt.style.use('seaborn-v0_8-darkgrid')
    
    # 1. Plot Queue Size Over Time
    plt.figure(figsize=(10, 6))
    plt.plot(df['time_step'], df['waiting_vehicles'], label='Waiting Vehicles', color='#d62728', linewidth=2)
    plt.title('Vehicle Queue Size Over Time', fontsize=14, fontweight='bold')
    plt.xlabel('Time Step (Minutes)', fontsize=12)
    plt.ylabel('Number of Vehicles', fontsize=12)
    plt.fill_between(df['time_step'], df['waiting_vehicles'], alpha=0.3, color='#d62728')
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'queue_size.png'), dpi=300)
    plt.close()

    # 2. Plot Battery Inventory Over Time
    plt.figure(figsize=(10, 6))
    plt.plot(df['time_step'], df['available_batteries'], label='Available (Charged)', color='#2ca02c', linewidth=2)
    plt.plot(df['time_step'], df['charging_batteries'], label='Charging (Depleted)', color='#ff7f0e', linewidth=2)
    plt.title('Battery Inventory Over Time', fontsize=14, fontweight='bold')
    plt.xlabel('Time Step (Minutes)', fontsize=12)
    plt.ylabel('Number of Batteries', fontsize=12)
    plt.fill_between(df['time_step'], df['available_batteries'], alpha=0.1, color='#2ca02c')
    plt.fill_between(df['time_step'], df['charging_batteries'], alpha=0.1, color='#ff7f0e')
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'battery_inventory.png'), dpi=300)
    plt.close()
    
    # 3. Throughput Trend (Rolling Window)
    # Calculate swaps per step, then rolling mean over 60 steps (1 hour)
    swaps_per_step = df['total_swaps'].diff().fillna(0)
    rolling_throughput = swaps_per_step.rolling(window=60, min_periods=1).mean() * 60 # swaps per hour
    
    plt.figure(figsize=(10, 6))
    plt.plot(df['time_step'], rolling_throughput, label='Throughput (Swaps/Hour, 60m rolling)', color='#1f77b4', linewidth=2)
    plt.title('Throughput Trend', fontsize=14, fontweight='bold')
    plt.xlabel('Time Step (Minutes)', fontsize=12)
    plt.ylabel('Swaps per Hour', fontsize=12)
    plt.fill_between(df['time_step'], rolling_throughput, alpha=0.2, color='#1f77b4')
    plt.legend(loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'throughput_trend.png'), dpi=300)
    plt.close()

    # 4. Wait Time Analysis
    if completed_vehicles:
        swap_times = [v.swap_time for v in completed_vehicles]
        wait_times = [v.wait_time for v in completed_vehicles]
        
        plt.figure(figsize=(10, 6))
        plt.scatter(swap_times, wait_times, alpha=0.6, color='#9467bd', edgecolors='w', s=50)
        
        # Add a moving average trendline
        if len(swap_times) > 10:
            s_df = pd.DataFrame({'swap': swap_times, 'wait': wait_times}).sort_values('swap')
            plt.plot(s_df['swap'], s_df['wait'].rolling(window=10).mean(), color='red', label='10-Vehicle Moving Average', linewidth=2)
            plt.legend()
            
        plt.title('Wait Time Analysis per Vehicle', fontsize=14, fontweight='bold')
        plt.xlabel('Swap Time Step (Minutes)', fontsize=12)
        plt.ylabel('Wait Time (Minutes)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'wait_time_analysis.png'), dpi=300)
        plt.close()

    # 5. Charger Utilization Graph
    df['active_chargers'] = df['charging_batteries'].clip(upper=CHARGERS_COUNT)
    df['utilization'] = (df['active_chargers'] / CHARGERS_COUNT) * 100
    
    plt.figure(figsize=(10, 6))
    plt.plot(df['time_step'], df['utilization'], label='Charger Utilization %', color='#e377c2', linewidth=2)
    plt.title('Charger Utilization Over Time', fontsize=14, fontweight='bold')
    plt.xlabel('Time Step (Minutes)', fontsize=12)
    plt.ylabel('Utilization (%)', fontsize=12)
    plt.ylim(0, 105)
    plt.fill_between(df['time_step'], df['utilization'], alpha=0.2, color='#e377c2')
    plt.axhline(y=100, color='r', linestyle='--', alpha=0.5, label='Max Capacity')
    plt.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'charger_utilization.png'), dpi=300)
    plt.close()

    logger.info(f"All professional plots saved successfully to the '{output_dir}' directory.")

def main() -> None:
    """
    Entry point for the application.
    Runs the simulation, logs summary metrics, and generates plots.
    """
    logger.info("Initializing EV Battery Swapping Engine...")
    
    # Run the simulation
    sim = Simulation()
    history = sim.run()
    
    # Output Summary Metrics
    summary = sim.get_summary_metrics()
    logger.info("--- Simulation Summary ---")
    logger.info(f"Total Vehicles Arrived: {summary['total_vehicles_arrived']:.0f}")
    logger.info(f"Total Swaps Completed: {summary['total_swaps_completed']:.0f}")
    logger.info(f"Average Wait Time: {summary['average_wait_time']:.2f} time steps")
    logger.info(f"Throughput: {summary['throughput_per_step']:.4f} swaps/step")
    
    # Convert history to a Pandas DataFrame for easy plotting
    df = pd.DataFrame(history)
    
    # Generate visualisations
    plot_metrics(df, sim.completed_vehicles)

if __name__ == "__main__":
    main()
