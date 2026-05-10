from dataclasses import dataclass
from typing import Optional

@dataclass
class Vehicle:
    """
    Represents an electric vehicle requesting a battery swap.
    """
    vehicle_id: int
    arrival_time: int
    swap_time: Optional[int] = None

    @property
    def wait_time(self) -> int:
        """
        Calculates the total time the vehicle waited in the queue.
        Returns 0 if it hasn't swapped yet.
        """
        if self.swap_time is not None:
            return self.swap_time - self.arrival_time
        return 0
