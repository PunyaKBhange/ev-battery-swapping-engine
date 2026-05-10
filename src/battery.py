from dataclasses import dataclass
from typing import Optional
from typing import Optional

@dataclass
class Battery:
    """
    Represents an EV battery in the simulation.
    """
    battery_id: int
    is_charged: bool = True
    charge_time_remaining: int = 0

    def start_charging(self, charge_time_steps: int) -> None:
        """
        Initiates the charging process for a depleted battery.
        
        Args:
            charge_time_steps (int): The number of time steps required to charge the battery.
        """
        self.is_charged = False
        self.charge_time_remaining = charge_time_steps

    def charge_step(self) -> None:
        """
        Advances the charging state by one time step.
        """
        if not self.is_charged and self.charge_time_remaining > 0:
            self.charge_time_remaining -= 1
            if self.charge_time_remaining == 0:
                self.is_charged = True
