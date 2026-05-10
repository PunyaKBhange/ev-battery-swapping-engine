from typing import List
from src.battery import Battery


class Optimizer:
    """
    Handles optimization logic for the battery station.
    Currently implements a simple FIFO charging algorithm,
    prioritizing chargers for the batteries that arrived first.
    """
    
    def __init__(self, chargers_count: int) -> None:
        """
        Initializes the optimizer.
        
        Args:
            chargers_count (int): Maximum number of chargers available.
        """
        self.chargers_count = chargers_count

    def allocate_chargers(self, charging_queue: List[Battery]) -> None:
        """
        Allocates chargers to batteries based on FIFO logic.
        Ensures that only a maximum of CHARGERS_COUNT batteries
        are actively charging at any given time step.
        
        Args:
            charging_queue (List[Battery]): List of batteries currently connected to chargers or waiting for one.
        """
        # In a FIFO implementation, the batteries that are earliest in the list 
        # (which represents the earliest to enter the charging queue) get priority.
        
        active_chargers = 0
        
        for battery in charging_queue:
            if not battery.is_charged:
                if active_chargers < self.chargers_count:
                    battery.charge_step()
                    active_chargers += 1
                else:
                    # No chargers available for this battery in this time step
                    pass
