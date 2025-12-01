
# Project Overview

This project is a scientific experiment to analyze the motion behavior of a LEGO EV3 differential drive robot. The core objective is to execute and measure three distinct motions—Left Arc, Straight, and Right Arc—to understand the robot's real-world performance, accuracy, and precision.

The experiment involves both collecting data from the robot's internal motor encoders and performing manual measurements of its final poses. The data is then processed, visualized, and statistically analyzed to compare the intended motion with the actual executed motion, highlighting discrepancies and identifying potential sources of error.

# Key Files

- **`Assignment_3/Assignment_3.ipynb`**: The main Jupyter Notebook for data analysis. It includes outlier detection, Gaussian fitting, PCA for uncertainty ellipses, and statistical tests.
    - **Outlier Removal**: Implements Chebyshev's inequality to identify and remove outliers from the manual measurement data.
    - **Gaussian Fitting**: Fits a Gaussian distribution to the cleaned data for each motion (Left, Straight, Right) to determine the mean and standard deviation of the final poses.
    - **Uncertainty Ellipses**: Uses Principal Component Analysis (PCA) to compute and visualize 2-sigma uncertainty ellipses, representing the covariance of the robot's final position.
    - **Statistical Analysis**: Performs a chi-square test to evaluate the goodness of fit of the data to the expected distributions and summarizes the findings in statistical tables.
- **`report_2.ipynb`**: A Jupyter Notebook report summarizing the experimental setup, methodology, and key findings from the manual motion observation.
- **`EV3_Control (1).py`**: The MicroPython script used to control the LEGO EV3 robot. It defines the robot's movements and logs encoder data.
- **`data/`**: This directory contains the raw and processed data from the experiments, including manual readings and robot path data from different groups.
- **`Assignment_3/data/`**: This directory contains the data used in the Assignment 3 analysis, including manual readings and robot path data.

# Building and Running

This project is primarily based on data analysis in Jupyter Notebooks. To replicate the analysis, you will need to have a Python environment with the following libraries installed:

- `pandas`
- `numpy`
- `matplotlib`
- `scipy`
- `statsmodels`
- `openpyxl`

To run the robot control script, you will need a LEGO EV3 brick with `ev3dev` or a similar MicroPython environment installed.

## Running the Analysis

1.  **Open the Jupyter Notebook**: Launch Jupyter and open the `Assignment_3/Assignment_3.ipynb` file.
2.  **Run the cells**: Execute the cells in the notebook sequentially to perform the data loading, cleaning, analysis, and visualization.

## Running the Robot

1.  **Transfer the script**: Copy the `EV3_Control (1).py` script to your LEGO EV3 brick.
2.  **Execute the script**: Run the script on the EV3. The robot will wait for a button press to initiate a motion sequence.

# Development Conventions

- **Data Storage**: Raw data is stored in `.xlsx` files, while processed data and robot paths are stored in `.csv` files.
- **Coordinate System**: The experiment uses a standard coordinate system where the X-axis is forward and the Y-axis is to the right.
- **Analysis**: The analysis is performed in a structured manner within the Jupyter Notebook, with clear sections for each stage of the process (outlier removal, Gaussian fitting, etc.).
- **Visualization**: The project uses `matplotlib` to generate plots for visualizing robot paths, data distributions, and uncertainty ellipses.
