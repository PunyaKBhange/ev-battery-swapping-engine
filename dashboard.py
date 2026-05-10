import streamlit as st
import pandas as pd
import time
from src.simulation import Simulation

# Set page config
st.set_page_config(page_title="EV Battery Swapping Engine", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for Professional Light Theme and Modern Cards
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp {
        background-color: #F8F9FA;
        color: #212529;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #212529 !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Metric Cards Styling */
    div[data-testid="metric-container"] {
        background-color: #FFFFFF;
        border: 1px solid #E9ECEF;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease-in-out;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 10px rgba(0, 0, 0, 0.5);
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E9ECEF;
    }
    
    /* Progress Bar */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
    }
    
    /* Status Text */
    .status-running {
        color: #00E676;
        font-weight: bold;
    }
    .status-paused {
        color: #FFEA00;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.title("⚡ EV Battery Swapping Engine")
st.markdown("A real-time simulation dashboard for EV charging stations.")

# Sidebar Configuration
st.sidebar.header("Simulation Settings")

initial_batteries = st.sidebar.number_input("Initial Batteries", min_value=10, max_value=500, value=50)
chargers_count = st.sidebar.number_input("Chargers Count", min_value=5, max_value=200, value=20)
arrival_prob = st.sidebar.slider("Vehicle Arrival Probability", min_value=0.01, max_value=1.0, value=0.2)
charge_time = st.sidebar.number_input("Charging Time (steps)", min_value=10, max_value=300, value=60)
sim_steps = st.sidebar.number_input("Simulation Duration (steps)", min_value=100, max_value=5000, value=1440)

# Speed control
speed_control = st.sidebar.slider("Simulation Speed (ms per step)", min_value=0, max_value=500, value=50)

# Controls
st.sidebar.markdown("### Controls")
col1, col2, col3 = st.sidebar.columns(3)
start_btn = col1.button("Start")
pause_btn = col2.button("Pause")
reset_btn = col3.button("Reset")

# Initialize Session State
if 'sim' not in st.session_state or reset_btn:
    st.session_state.sim = Simulation(
        initial_batteries=initial_batteries,
        chargers_count=chargers_count,
        arrival_probability=arrival_prob,
        charge_time_steps=charge_time,
        simulation_steps=sim_steps
    )
    st.session_state.running = False
    st.session_state.step = 0

if 'prev_metrics' not in st.session_state:
    st.session_state.prev_metrics = {
        'swaps': 0, 'queue': 0, 'wait': 0.0, 'avail': initial_batteries
    }

if start_btn:
    st.session_state.running = True
if pause_btn:
    st.session_state.running = False

# Status Indicator and Progress
status_col, progress_col = st.columns([1, 4])
status_text = status_col.empty()
progress_bar = progress_col.empty()

if st.session_state.running:
    status_text.markdown("<div class='status-running'>🟢 Status: RUNNING</div>", unsafe_allow_html=True)
elif st.session_state.step > 0 and st.session_state.step < sim_steps:
    status_text.markdown("<div class='status-paused'>⏸️ Status: PAUSED</div>", unsafe_allow_html=True)
elif st.session_state.step >= sim_steps:
    status_text.markdown("<div style='color: #29B6F6; font-weight: bold;'>✅ Status: COMPLETED</div>", unsafe_allow_html=True)
else:
    status_text.markdown("<div style='color: #B0BEC5; font-weight: bold;'>⚪ Status: READY</div>", unsafe_allow_html=True)

progress_bar.progress(st.session_state.step / sim_steps)

# Layout for metrics
m1, m2, m3, m4 = st.columns(4)
metric_swaps = m1.empty()
metric_queue = m2.empty()
metric_wait = m3.empty()
metric_avail = m4.empty()

st.markdown("---")

# Layout for charts with Titles
c1, c2 = st.columns(2)
with c1:
    st.subheader("Vehicle Queue Size")
    chart_queue = st.empty()
with c2:
    st.subheader("Battery Inventory")
    chart_inventory = st.empty()

c3, c4 = st.columns(2)
with c3:
    st.subheader("Charger Utilization (%)")
    chart_utilization = st.empty()
with c4:
    st.subheader("Cumulative Throughput (Total Swaps)")
    chart_throughput = st.empty()

sim = st.session_state.sim

def update_ui() -> None:
    """Updates the Streamlit UI components with the latest simulation metrics."""
    # Update real-time metric cards
    summary = sim.get_summary_metrics()
    current_metrics = sim.station.get_metrics()
    
    # Calculate Deltas
    swaps_val = int(summary['total_swaps_completed'])
    queue_val = current_metrics['waiting_vehicles']
    wait_val = summary['average_wait_time']
    avail_val = current_metrics['available_batteries']
    
    delta_swaps = swaps_val - st.session_state.prev_metrics['swaps']
    delta_queue = queue_val - st.session_state.prev_metrics['queue']
    delta_wait = wait_val - st.session_state.prev_metrics['wait']
    delta_avail = avail_val - st.session_state.prev_metrics['avail']
    
    # Store for next tick
    st.session_state.prev_metrics = {
        'swaps': swaps_val, 'queue': queue_val, 'wait': wait_val, 'avail': avail_val
    }
    
    metric_swaps.metric("Total Swaps", f"{swaps_val}", delta=f"{delta_swaps}" if delta_swaps else None)
    metric_queue.metric("Active Queue Length", f"{queue_val}", delta=f"{delta_queue}" if delta_queue else None, delta_color="inverse")
    metric_wait.metric("Average Wait Time", f"{wait_val:.2f}m", delta=f"{delta_wait:.2f}" if delta_wait else None, delta_color="inverse")
    metric_avail.metric("Available Batteries", f"{avail_val}", delta=f"{delta_avail}" if delta_avail else None)
    
    # Update progress bar
    progress_bar.progress(st.session_state.step / sim_steps)
    
    # Update charts if we have history
    if sim.history:
        df = pd.DataFrame(sim.history)
        
        # 1. Queue size
        chart_queue.line_chart(df.set_index('time_step')['waiting_vehicles'], use_container_width=True, color="#d62728")
        
        # 2. Battery Inventory (Charged vs Depleted)
        chart_inventory.line_chart(df.set_index('time_step')[['available_batteries', 'charging_batteries']], use_container_width=True)
        
        # 3. Charger Utilization
        df['active_chargers'] = df['charging_batteries'].clip(upper=chargers_count)
        df['utilization'] = (df['active_chargers'] / chargers_count) * 100
        chart_utilization.line_chart(df.set_index('time_step')['utilization'], use_container_width=True, color="#e377c2")
        
        # 4. Cumulative Throughput
        chart_throughput.line_chart(df.set_index('time_step')['total_swaps'], use_container_width=True, color="#1f77b4")

# Main Simulation Loop (Live Updates)
if st.session_state.running:
    while st.session_state.step < sim_steps and st.session_state.running:
        # Tick the simulation for one step
        sim.current_step = st.session_state.step
        sim.tick()
        sim._record_metrics()
        
        st.session_state.step += 1
        
        # Update UI every frame to make it look smooth and "live"
        # We can optimize by skipping frames if speed is very fast
        frames_to_skip = 1 if speed_control > 10 else 10
        if st.session_state.step % frames_to_skip == 0:
            update_ui()
            
        if speed_control > 0:
            time.sleep(speed_control / 1000.0)
            
    # Final update to ensure UI is flush with latest state
    update_ui()
    if st.session_state.step >= sim_steps:
        st.success("Simulation Complete! Hit Reset to run again with new parameters.")
        st.session_state.running = False
else:
    # If paused or just loaded, show current static state
    update_ui()
