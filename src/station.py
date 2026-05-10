from collections import deque
from typing import List, Deque, Dict, Any
from src.battery import Battery
from src.vehicle import Vehicle
from src.optimizer import Optimizer
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class Station:
    """
    Manages the core operations of the battery swapping station,
    including inventory, queuing, and swaps.
    """
    
    def __init__(self, initial_batteries_count: int, optimizer: Optimizer, charge_time_steps: int) -> None:
        """
        Initializes the station with a set number of fully charged batteries.
        
        Args:
            initial_batteries_count (int): Number of batteries to start with.
            optimizer (Optimizer): The optimizer instance to handle charging logic.
            charge_time_steps (int): Time steps required to charge a battery.
        """
        self.available_batteries: Deque[Battery] = deque(
            [Battery(battery_id=i) for i in range(initial_batteries_count)]
        )
        self.charging_batteries: List[Battery] = []
        self.waiting_vehicles: Deque[Vehicle] = deque()
        
        self.optimizer = optimizer
        self.charge_time_steps = charge_time_steps
        self.total_swaps: int = 0
        
        logger.info(f"Station initialized with {initial_batteries_count} batteries.")

    def handle_arrival(self, vehicle: Vehicle) -> None:
        """
        Adds a newly arrived vehicle to the waiting queue.
        
        Args:
            vehicle (Vehicle): The vehicle arriving at the station.
        """
        self.waiting_vehicles.append(vehicle)
        logger.debug(f"Vehicle {vehicle.vehicle_id} arrived at step {vehicle.arrival_time}.")

    def process_charging(self) -> None:
        """
        Advances the charging state of all batteries currently in the charging queue.
        Utilizes the optimizer to allocate charging slots.
        """
        # Allocate chargers to the charging queue
        self.optimizer.allocate_chargers(self.charging_batteries)
        
        # Check for fully charged batteries and move them to available queue
        newly_charged = [b for b in self.charging_batteries if b.is_charged]
        
        for battery in newly_charged:
            self.charging_batteries.remove(battery)
            self.available_batteries.append(battery)
            logger.debug(f"Battery {battery.battery_id} is fully charged and available.")

    def attempt_swaps(self, current_time: int) -> None:
        """
        Attempts to swap batteries for waiting vehicles if charged batteries are available.
        
        Args:
            current_time (int): The current simulation time step.
        """
        while self.waiting_vehicles and self.available_batteries:
            # Pop vehicle from queue
            vehicle = self.waiting_vehicles.popleft()
            
            # Pop a fully charged battery
            charged_battery = self.available_batteries.popleft()
            
            # Record swap
            vehicle.swap_time = current_time
            self.total_swaps += 1
            
            # Simulate returning a depleted battery
            # In real life, the vehicle's old battery becomes a new depleted battery.
            # We can just recycle the ID of the battery we gave out, but mark it depleted.
            # However, better logic is: the station receives a depleted battery with a new ID
            # or just reuse the `charged_battery` object by resetting its state, 
            # effectively treating it as the battery received from the vehicle.
            depleted_battery = Battery(battery_id=charged_battery.battery_id)
            depleted_battery.start_charging(charge_time_steps=self.charge_time_steps)
            self.charging_batteries.append(depleted_battery)
            
            logger.debug(
                f"Swap successful for Vehicle {vehicle.vehicle_id} at step {current_time}. "
                f"Wait time: {vehicle.wait_time}."
            )

    def get_metrics(self) -> Dict[str, Any]:
        """
        Returns a snapshot of the current station metrics.
        
        Returns:
            Dict[str, Any]: Current metrics like queue sizes and available inventory.
        """
        return {
            'available_batteries': len(self.available_batteries),
            'charging_batteries': len(self.charging_batteries),
            'waiting_vehicles': len(self.waiting_vehicles),
            'total_swaps': self.total_swaps
        }
