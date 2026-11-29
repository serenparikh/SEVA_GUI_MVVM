"""Minimal, standalone example: detect a potentiostat, run one short CV
scan, and save the data to a CSV file.

This talks to the pyBEEP driver directly -- no REST API, no GUI -- so you
can see the three core driver calls in isolation. Run it on the machine the
potentiostat is physically plugged into (the Pi), using its venv:

    /opt/box/SEVA_GUI_MVVM-main/.venv/bin/python scripts/simple_cv_experiment.py
"""

from pyBEEP.controller import connect_to_potentiostats

# 1. Detect connected potentiostats: scans serial ports for the device's
#    USB vendor/product ID and returns one ready-to-use controller per unit.
controllers = connect_to_potentiostats()
controller = controllers[0]
print(f"Found {len(controllers)} device(s); using the first one.")

# 2. Describe a simple Cyclic Voltammetry (CV) experiment: sweep the
#    potential from `start` to `vertex1`, to `vertex2`, and back to `end`.
cv_params = {
    "start": 0.0,
    "vertex1": 0.95,
    "vertex2": -0.20,
    "end": 0.10,
    "scan_rate": 0.05,  # V/s
    "cycles": 1,
}

# 3. Run it. apply_measurement() builds the waveform, sends it to the
#    hardware, streams the live readings to disk, and blocks until done.
controller.apply_measurement(
    mode="CV",
    params=cv_params,
    folder=".",
    filename="cv_demo.csv",
)
print("Done. Data saved to cv_demo.csv")

# 4. Release the serial connection so the port is free for the next run.
controller.device.device.serial.close()
