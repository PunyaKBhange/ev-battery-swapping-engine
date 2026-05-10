"""
Configuration constants and simulation parameters.
"""

# Simulation Parameters
SIMULATION_STEPS = 1440  # Represents minutes in a day (24 * 60)
ARRIVAL_PROBABILITY = 0.2  # 20% chance of a vehicle arriving each step (minute)

# Station Setup
INITIAL_BATTERIES = 50   # Total batteries in the station initially (all fully charged)
CHARGERS_COUNT = 20      # Number of available charging slots

# Battery Parameters
CHARGE_TIME_STEPS = 60   # Time steps required to fully charge a depleted battery
