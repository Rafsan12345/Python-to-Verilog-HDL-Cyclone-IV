# **Python to Verilog HDL Generator for Cyclone IV FPGA**

This repository provides a structured workflow for designing digital hardware in Python and converting it directly into synthesizable Verilog HDL for Intel/Altera Cyclone IV FPGA boards. By leveraging the MyHDL hardware description library, designers can write modular, readable, and maintainable hardware logic in Python while generating pure IEEE 1364 compliant Verilog files ready for compilation in Intel Quartus Prime.

Workflow Overview and Step-by-Step Guide
Step 1: Environment Setup
Begin by installing Python 3 along with the MyHDL library on your development machine. Ensure that Intel Quartus Prime Lite Edition is installed with device support packages for the Cyclone IV FPGA family so you can synthesize the generated hardware files.

Step 2: Designing Hardware Modules in Python
Structure your hardware design using Python functions decorated as hardware blocks. Define your input and output ports using hardware signals, specifying exact bit-widths for multi-bit buses and dedicated reset behaviors. Separate your logic cleanly into sequential blocks for clock-driven registers and combinational blocks for direct wire assignments and logic gates.

Step 3: Organizing Multi-Module Hierarchies
For larger projects, break complex designs down into smaller, reusable sub-modules such as clock dividers, counters, or controllers. Instantiate and connect these sub-modules inside a single top-level wrapper module using internal wire signals to pass data between blocks cleanly.

Step 4: Generating Pure Verilog Files
Execute the Python conversion routine at the entry point of your script. Configure the converter to output standard Verilog while disabling automatic testbench generation so that only clean, synthesis-ready source files are produced in your project directory.

Step 5: Synthesis and Pin Assignment in Quartus Prime
Create a new project in Intel Quartus Prime targeting your specific Cyclone IV device model. Import the generated Verilog file or files into the project and assign the main wrapper module as the Top-Level Entity. Run initial analysis and synthesis, then open the Pin Planner to map your logical clock, reset, and peripheral ports to the physical pins of your development board.

Step 6: Compilation and Hardware Programming
Run a full compilation to generate the final programming file. Connect your Cyclone IV board to your computer via a USB-Blaster programmer, open the Quartus Programmer tool, and flash the compiled bitstream directly onto the FPGA chip to verify your hardware design in real time.

License
This project is open-source and available under the MIT License.
