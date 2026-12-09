# Engine Health Monitoring

A simple Python project that simulates engine sensors (temperature, oil pressure,
RPM, vibration, battery voltage), checks them against safe limits, calculates a
health score (0-100), shows alerts, and logs data to CSV.

## Requirements
- Python 3.7 or newer (no extra libraries needed)

## Run
    python engine_health_monitor.py

Press Ctrl+C to stop. Readings are saved to `engine_log.csv`.

## Customize
- Edit `LIMITS` and `WEIGHTS` at the top of the script to match your engine.
- Replace `EngineSimulator.read()` with real sensor input (Arduino/ESP32 via
  pyserial, or OBD-II via python-obd).

## Health Score
- 80-100: GOOD
- 50-79: FAIR - inspect soon
- 0-49: POOR - stop and service engine
