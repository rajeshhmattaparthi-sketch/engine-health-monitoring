"""
Engine Health Monitoring - simple base project
------------------------------------------------
Simulates engine sensors, checks each reading against safe limits,
computes a health score (0-100), raises alerts, and logs data to CSV.

Run:  python engine_health_monitor.py
Stop: Ctrl+C
"""

import csv
import random
import time
from datetime import datetime

# ---------------- Configuration ----------------
# (warning_low, warning_high, critical_low, critical_high)
LIMITS = {
    "temperature_c":   (70, 100, 60, 115),     # coolant temperature
    "oil_pressure_psi": (30, 70, 20, 80),      # oil pressure
    "rpm":             (700, 5500, 500, 6500),  # engine speed
    "vibration_mm_s":  (0, 6, 0, 10),          # vibration velocity
    "battery_v":       (12.0, 14.8, 11.0, 15.5),
}

# How much each sensor affects the final health score
WEIGHTS = {
    "temperature_c": 30,
    "oil_pressure_psi": 30,
    "rpm": 10,
    "vibration_mm_s": 20,
    "battery_v": 10,
}

LOG_FILE = "engine_log.csv"
READ_INTERVAL_SEC = 1.0


# ---------------- Sensor simulation ----------------
class EngineSimulator:
    """Generates realistic-looking sensor values with occasional faults."""

    def __init__(self):
        self.temp = 85.0
        self.oil = 45.0
        self.rpm = 2000.0
        self.vib = 2.0
        self.batt = 13.8

    def read(self):
        self.temp += random.uniform(-1.5, 1.8)
        self.oil += random.uniform(-2.0, 2.0)
        self.rpm += random.uniform(-250, 250)
        self.vib += random.uniform(-0.5, 0.6)
        self.batt += random.uniform(-0.15, 0.15)

        # Random fault injection (about 4% chance per reading)
        if random.random() < 0.04:
            fault = random.choice(["overheat", "low_oil", "vibration"])
            if fault == "overheat":
                self.temp += random.uniform(10, 20)
            elif fault == "low_oil":
                self.oil -= random.uniform(10, 20)
            else:
                self.vib += random.uniform(3, 6)

        # Keep values in a physical range
        self.temp = max(40, min(self.temp, 140))
        self.oil = max(5, min(self.oil, 100))
        self.rpm = max(600, min(self.rpm, 7000))
        self.vib = max(0, min(self.vib, 15))
        self.batt = max(10, min(self.batt, 16))

        return {
            "temperature_c": round(self.temp, 1),
            "oil_pressure_psi": round(self.oil, 1),
            "rpm": int(self.rpm),
            "vibration_mm_s": round(self.vib, 2),
            "battery_v": round(self.batt, 2),
        }


# ---------------- Analysis ----------------
def check_sensor(name, value):
    """Return 'OK', 'WARNING' or 'CRITICAL' for one sensor."""
    w_low, w_high, c_low, c_high = LIMITS[name]
    if value <= c_low or value >= c_high:
        return "CRITICAL"
    if value < w_low or value > w_high:
        return "WARNING"
    return "OK"


def analyze(reading):
    """Return (health_score, status_per_sensor, alerts)."""
    score = 100.0
    statuses, alerts = {}, []
    for name, value in reading.items():
        status = check_sensor(name, value)
        statuses[name] = status
        if status == "WARNING":
            score -= WEIGHTS[name] * 0.4
            alerts.append(f"WARNING  - {name} = {value}")
        elif status == "CRITICAL":
            score -= WEIGHTS[name] * 1.0
            alerts.append(f"CRITICAL - {name} = {value}")
    return max(0, round(score)), statuses, alerts


def overall_label(score):
    if score >= 80:
        return "GOOD"
    if score >= 50:
        return "FAIR - inspect soon"
    return "POOR - stop & service engine"


# ---------------- Logging ----------------
def init_log():
    with open(LOG_FILE, "w", newline="") as f:
        csv.writer(f).writerow(["time", *LIMITS.keys(), "health_score"])


def write_log(reading, score):
    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow(
            [datetime.now().strftime("%H:%M:%S"), *reading.values(), score]
        )


# ---------------- Main loop ----------------
def main():
    engine = EngineSimulator()
    init_log()
    print("Engine Health Monitoring started (Ctrl+C to stop)\n")

    scores = []
    try:
        while True:
            reading = engine.read()
            score, statuses, alerts = analyze(reading)
            scores.append(score)
            write_log(reading, score)

            print("-" * 52)
            print(datetime.now().strftime("%H:%M:%S"))
            for name, value in reading.items():
                print(f"  {name:<18}: {value:<8} [{statuses[name]}]")
            print(f"  Health Score       : {score}/100  ->  {overall_label(score)}")
            for a in alerts:
                print(f"  ! {a}")

            time.sleep(READ_INTERVAL_SEC)
    except KeyboardInterrupt:
        if scores:
            print("\n\nMonitoring stopped.")
            print(f"Readings: {len(scores)} | Average health: "
                  f"{sum(scores) / len(scores):.1f} | Lowest: {min(scores)}")
            print(f"Data saved to {LOG_FILE}")


if __name__ == "__main__":
    main()
