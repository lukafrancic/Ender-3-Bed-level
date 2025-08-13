This repo features a simple Python script and a hand written G-code file.

# Python option

First you need a working Python installation. Download and install python (preferably a secure release)
https://www.python.org/downloads/.

Install localy or globaly (in case you install localy remember the Python installation path).

Download this repository and extract. Open a terminal/command prompt in this folder.

Run the following commands (These commands work on Windows machines):

- {your_python_path}\python -m venv .venv
- call .venv\Scripts\activate
- pip install req.txt

Now connect your 3D printer. Check the correct COM port on your device and edit the meas_bed.py file (Line 167).

Run the py file in your terminal.

- python meas_bed.py

To stop the script press CTRL + C.

# G-Code option

Install Repetier Host. https://www.repetier.com/

Connect to your 3D printer and run the meas_bed.gcode file.
The probed values in the bed corners should be displayed on the terminal. Keep adjusting the bed screws until the bed gets leveled.
