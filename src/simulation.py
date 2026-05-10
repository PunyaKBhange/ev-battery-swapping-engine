import random
from typing import List, Dict, Any
from src.station import Station
from src.optimizer import Optimizer
from src.vehicle import Vehicle
from src.config import SIMULATION_STEPS, ARRIVAL_PROBABILITY, INITIAL_BATTERIES, CHARGERS_COUNT, CHARGE_TIME_STEPS
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class Simulation:
    """
    Core simulation engine that runs the time-step loop.
    """
    
    def __init__(self, 
                 initial_batteries: int = INITIAL_BATTERIES,
                 chargers_count: int = CHARGERS_COUNT,
                 arrival_probability: float = ARRIVAL_PROBABILITY,
                 charge_time_steps: int = CHARGE_TIME_STEPS,
                 simulation_steps: int = SIMULATION_STEPS) -> None:
        """
        Initializes the simulation environment and station.
        """
        self.simulation_steps = simulation_steps
        self.arrival_probability = arrival_probability
        
        self.optimizer = Optimizer(chargers_count=chargers_count)
        self.station = Station(initial_batteries_count=initial_batteries, optimizer=self.optimizer, charge_time_steps=charge_time_steps)
        self.current_step: int = 0
        self.total_vehicles: int = 0
        self.history: List[Dict[str, Any]] = []
        self.completed_vehicles: List[Vehicle] = []

    def run(self) -> List[Dict[str, Any]]:
        """
        Executes the simulation loop over the predefined number of steps.
        
        Returns:
            List[Dict[str, Any]]: A list of metrics recorded at each time step.
        """
        logger.info("Starting simulation...")
        
        for step in range(self.simulation_steps):
            self.current_step = step
            self.tick()
            self._record_metrics()
            
        logger.info("Simulation completed.")
        return self.history

    def tick(self) -> None:
        """
        Advances the simulation by one time step.
        Handles arrivals, charging, and swapping.
        """
        # 1. Determine if a new vehicle arrives
        if random.random() < self.arrival_probability:
            self.total_vehicles += 1
            vehicle = Vehicle(vehicle_id=self.total_vehicles, arrival_time=self.current_step)
            self.station.handle_arrival(vehicle)
            
        # 2. Advance charging process for batteries at the station
        self.station.process_charging()
        
        # 3. Attempt to swap batteries for waiting vehicles
        # Keep track of vehicles that get swapped so we can collect their stats
        vehicles_before = list(self.station.waiting_vehicles)
        self.station.attempt_swaps(current_time=self.current_step)
        vehicles_after = list(self.station.waiting_vehicles)
        
        # Find which vehicles got processed in this tick
        processed = [v for v in vehicles_before if v not in vehicles_after]
        self.completed_vehicles.extend(processed)

    def _record_metrics(self) -> None:
        """
        Records the current state of the station for analysis.
        """
        metrics = self.station.get_metrics()
        metrics['time_step'] = self.current_step
        self.history.append(metrics)
        
    def get_summary_metrics(self) -> Dict[str, float]:
        """
        Calculates and returns summary metrics over the entire simulation.
        
        Returns:
            Dict[str, float]: Dictionary containing average wait time and throughput.
        """
        total_wait_time = sum(v.wait_time for v in self.completed_vehicles)
        swapped_count = len(self.completed_vehicles)
        
        avg_wait_time = total_wait_time / swapped_count if swapped_count > 0 else 0.0
        throughput = swapped_count / self.simulation_steps if self.simulation_steps > 0 else 0.0
        
        return {
            'total_vehicles_arrived': float(self.total_vehicles),
            'total_swaps_completed': float(swapped_count),
            'average_wait_time': avg_wait_time,
            'throughput_per_step': throughput
        }
