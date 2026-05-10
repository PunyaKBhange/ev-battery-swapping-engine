# ⚡ EV Battery Swapping Engine

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32.2-red)
![Pandas](https://img.shields.io/badge/Pandas-2.2.1-green)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8.3-orange)

A modular, professional-grade, Object-Oriented simulation engine designed to model the real-world operations of an Electric Vehicle (EV) battery swapping station. 

This engine simulates dynamic vehicle arrivals, queues, battery inventory management (charged vs. depleted), and the scheduling of battery charging slots using an optimiser. The project includes both a CLI-based statistical simulation with detailed plotting and an interactive web dashboard for real-time monitoring.

---

## 📑 Table of Contents
1. [Overview](#-overview)
2. [Features](#-features)
3. [Architecture](#-architecture)
4. [Prerequisites](#-prerequisites)
5. [Installation](#-installation)
6. [Running the Application](#-running-the-application)
    - [CLI Simulation (main.py)](#1-cli-simulation)
    - [Interactive Dashboard (dashboard.py)](#2-interactive-dashboard)
7. [Expected Outputs](#-expected-outputs)
8. [Configuration](#-configuration)
9. [Extending the Engine](#-extending-the-engine)

---

## 🌟 Overview
As electric vehicles become more prevalent, battery swapping stations offer a fast alternative to plug-in charging. This project simulates such a station. Vehicles arrive dynamically (based on a probability model), wait in a queue if no charged batteries are available, and receive a charged battery once available. Depleted batteries are placed into charging bays, which are managed by an allocation optimizer. 

---

## ✨ Features
- **Dynamic Simulation Loop:** Runs a time-step based simulation representing minutes in a day.
- **Queue & Inventory Management:** Tracks waiting vehicles, available charged batteries, and charging depleted batteries.
- **Resource Optimization:** Allocates finite chargers to batteries (currently FIFO, extensible to smart scheduling).
- **Data Collection & Visualization:** Generates professional-grade matplotlib visualizations of throughput, wait times, queue sizes, and charger utilization.
- **Real-Time Interactive Dashboard:** Built with Streamlit, allows dynamic parameter tuning and visualizes the simulation as it runs.
- **Structured Logging:** Centralised logging for monitoring discrete simulation events.

---

## 🏗️ Architecture

The project is structured with production readiness in mind, prioritizing modularity and clear separation of concerns.

```text
ev-battery-swapping-engine/
├── src/
│   ├── __init__.py
│   ├── config.py              # Centralised simulation parameters & constants
│   ├── logger_config.py       # Centralized structured logging setup
│   ├── battery.py             # Battery dataclass and state management
│   ├── vehicle.py             # Vehicle dataclass tracking arrival and wait times
│   ├── station.py             # Core logic managing queues, inventory, and swaps
│   ├── optimizer.py           # Logic for allocating chargers to batteries
│   └── simulation.py          # Time-step engine governing the simulation loop
├── main.py                    # Entry point for CLI simulation and plot generation
├── dashboard.py               # Streamlit application for real-time visualization
├── requirements.txt           # Project dependencies
└── README.md                  # Project documentation
```

---

## 📋 Prerequisites
- **Python 3.8** or higher
- `pip` (Python package installer)

---

## ⚙️ Installation

Follow these steps to set up the project locally:

1. **Clone the repository** (or download the source code):
   ```bash
   git clone https://github.com/yourusername/ev-battery-swapping-engine.git
   cd ev-battery-swapping-engine
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On **Windows**:
     ```bash
     venv\Scripts\activate
     ```
   - On **macOS/Linux**:
     ```bash
     source venv/bin/activate
     ```

4. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Running the Application

This engine provides two distinct ways to run the simulation: a headless CLI mode that generates reports, and an interactive UI dashboard.

### 1. CLI Simulation

The CLI mode runs the simulation from start to finish at maximum speed, outputs summary metrics to the terminal, and generates static analysis graphs.

**Run the command:**
```bash
python main.py
```

**What happens:**
- The simulation runs for the configured number of steps (default: 1440 minutes / 24 hours).
- Detailed logs will be printed to the console.
- A summary of metrics (Total Swaps, Avg Wait Time, Throughput) is displayed.
- Professional graphs are generated and saved in the `output/` directory.

### 2. Interactive Dashboard

The interactive dashboard provides a beautiful web interface where you can tweak simulation parameters on the fly and watch the metrics update in real time.

**Run the command:**
```bash
streamlit run dashboard.py
```

**What happens:**
- Your default web browser will open a new tab pointing to `http://localhost:8501`.
- You can use the sidebar to adjust parameters like **Initial Batteries**, **Chargers Count**, **Arrival Probability**, and **Simulation Speed**.
- Click **Start** to watch the simulation run dynamically, visualizing Queue Size, Inventory, Charger Utilization, and Throughput as time progresses.

---

## 📊 Expected Outputs

If you run the CLI simulation (`main.py`), an `output/` directory is created containing the following charts:

1. **`queue_size.png`**: Tracks the number of vehicles waiting over time.
2. **`battery_inventory.png`**: Compares the stock of fully charged batteries vs. those currently charging.
3. **`throughput_trend.png`**: A 60-minute rolling average of station throughput (swaps per hour).
4. **`wait_time_analysis.png`**: A scatter plot of individual vehicle wait times over the course of the simulation.
5. **`charger_utilization.png`**: Shows what percentage of the station's chargers are actively in use.

---

## 🔧 Configuration

Default parameters are centralized in `src/config.py`. You can modify these to test different scenarios in the CLI mode. The Streamlit dashboard allows overriding these dynamically.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `SIMULATION_STEPS` | 1440 | Total time steps to run (e.g., 1440 mins = 24 hours). |
| `ARRIVAL_PROBABILITY` | 0.2 | Probability (0.0 to 1.0) of a vehicle arriving per step. |
| `INITIAL_BATTERIES` | 50 | Starting inventory of fully charged batteries. |
| `CHARGERS_COUNT` | 20 | Number of charging bays available at the station. |
| `CHARGE_TIME_STEPS` | 60 | Number of steps required to charge a battery from 0% to 100%. |

---

## 🛠️ Extending the Engine

The Object-Oriented design makes it easy to add advanced, real-world constraints:

- **Smart Charging (Optimizer):** Modify `src/optimizer.py` to implement advanced algorithms (e.g., charging batteries only during off-peak electricity price hours, or prioritising batteries that are closest to being fully charged).
- **Non-Linear Charging:** Update `src/battery.py` to model non-linear charging curves (e.g., fast charging up to 80%, then slow charging to 100%).
- **Time-Variant Arrivals:** Modify `src/simulation.py` to use distributions (like Poisson) or daily traffic profiles (rush hours) instead of a flat arrival probability.
- **Multi-Station Grids:** Wrap the station logic to simulate multiple stations across a city, allowing vehicles to reroute if one station's queue is too long.

---
*Developed for advanced agentic coding and simulation optimization.*
