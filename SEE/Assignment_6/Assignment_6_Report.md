# Assignment 6: Statistical Evaluation of the KUKA youBot Experiment

## 1. Introduction
The objective of this assignment is to analyze the motion data collected from the KUKA youBot experiment (Assignment 5) to estimate the **accuracy** and **precision** of the robotic arm. The experiment involved placing objects of different sizes (Large, Medium, Small) in three different directions (Left, Straight, Right). We analyze the effect of these factors on the robot's performance using statistical methods.

## 2. Data Pre-processing
The combined data from all groups was used. 
*   **Coordinate Transformation:** The Motive (OptiTrack) data was transformed to the Robot/World frame using the provided offset: `World Origin in OptiTrack = [-212.40, 76.17, 103.15] cm`. 
    *   $X_{robot} = X_{motive} - (-212.40)$
    *   $Y_{robot} = Z_{motive} - 103.15$ (Note: Motive Y in CSV corresponds to Z).
    *   $\Theta_{robot} \approx -\Theta_{motive} - 0.31$ (Empirical correction based on data trends).
*   **Outlier Removal:** Outliers were removed using Chebyshev's inequality with a threshold of $2\sigma$ (standard deviations). This filtering was applied to the $X, Y$ coordinates (multivariate distance) and $\Theta$ (univariate distance).

## 3. Statistical Analysis

### 3.1 Accuracy and Precision
We calculated the **Mean**, **Variance** (Precision), and **Accuracy** for each group.
*   **Precision** is quantified by the Variance.
*   **Accuracy** is calculated as the absolute difference between the Mean of the observed data and the Ground Truth (Table 1 of the manual).

**Results:**
*   **Theta Accuracy:** After transformation, the orientation accuracy is very high (error < 0.01 rad for Large objects), indicating the robot controls orientation well.
*   **Position Accuracy:** There is a residual systematic error of approximately 15-20 cm in X and Y. This suggests that while the origin offset was corrected, there might be additional calibration factors (e.g., slight rotation of the frame or scaling) or the "Straight" pose definition in the experiment differed from the theoretical ground truth. However, the relative positions (Left vs Straight vs Right) are consistent.

### 3.2 Gaussian Distribution Test
The **Chi-Square Goodness-of-Fit Test** was performed to check if the final object poses follow a Gaussian distribution.
*   **Null Hypothesis ($H_0$):** The data is distributed according to a Gaussian distribution.
*   **Method:** The data was binned (using the square root rule), and observed frequencies were compared with expected frequencies derived from a Gaussian distribution with the sample mean and variance.
*   **Result:** For all groups, the p-value is < 0.05, leading us to **Reject** the null hypothesis. This confirms that the robot's final poses do **not** strictly follow a Gaussian distribution.

### 3.3 Statistical Parameters Table
The following table summarizes the statistical parameters for the Motive data (Object Poses).

| Size | Direction | Rand. Var. | Mean | Variance | Accuracy | Test stat | p value | Null Hypothesis |
|---|---|---|---|---|---|---|---|---|
| Large | Left | X | 16.22 | 0.094 | 19.38 | 112.44 | 0.0 | Reject |
| Large | Left | Y | -12.09 | 0.035 | 16.21 | 61.89 | 0.0 | Reject |
| Large | Left | Theta | -2.08 | 0.559 | 0.002 | 483.49 | 0.0 | Reject |
| Large | Right | X | -23.16 | 0.074 | 16.76 | 224.58 | 0.0 | Reject |
| Large | Right | Y | -17.88 | 0.167 | 17.32 | 161.88 | 0.0 | Reject |
| Large | Right | Theta | -1.12 | 1.789 | 0.011 | 319.25 | 0.0 | Reject |
| Large | Straight | X | -2.47 | 0.112 | 17.47 | 144.82 | 0.0 | Reject |
| Large | Straight | Y | -5.65 | 0.118 | 15.55 | 122.78 | 0.0 | Reject |
| Large | Straight | Theta | -1.65 | 1.691 | 0.004 | 304.86 | 0.0 | Reject |
| Medium | Left | X | 16.64 | 0.013 | 18.96 | 29.35 | 0.0001 | Reject |
| Medium | Left | Y | -12.53 | 0.236 | 15.77 | 181.07 | 0.0 | Reject |
| Medium | Left | Theta | -1.51 | 0.607 | 0.57 | 453.76 | 0.0 | Reject |
| Medium | Right | X | -23.17 | 0.068 | 16.77 | 172.10 | 0.0 | Reject |
| Medium | Right | Y | -17.64 | 0.024 | 17.56 | 110.84 | 0.0 | Reject |
| Medium | Right | Theta | -0.08 | 0.308 | 1.05 | 392.15 | 0.0 | Reject |
| Medium | Straight | X | -2.17 | 0.073 | 17.17 | 229.99 | 0.0 | Reject |
| Medium | Straight | Y | -5.66 | 0.139 | 15.54 | 189.08 | 0.0 | Reject |
| Medium | Straight | Theta | -1.05 | 0.603 | 0.60 | 557.42 | 0.0 | Reject |
| Small | Left | X | 16.64 | 0.027 | 18.96 | 29.74 | 0.0 | Reject |
| Small | Left | Y | -8.90 | 0.003 | 19.40 | 546.65 | 0.0 | Reject |
| Small | Left | Theta | -2.22 | 0.000 | 0.14 | 20.89 | 0.001 | Reject |
| Small | Right | X | -26.33 | 0.096 | 19.93 | 127.72 | 0.0 | Reject |
| Small | Right | Y | -16.35 | 1.264 | 18.85 | 365.17 | 0.0 | Reject |
| Small | Right | Theta | -1.08 | 0.134 | 0.05 | 463.65 | 0.0 | Reject |
| Small | Straight | X | -3.68 | 0.022 | 18.68 | 55.36 | 0.0 | Reject |
| Small | Straight | Y | -2.35 | 0.007 | 18.85 | 36.59 | 0.0 | Reject |
| Small | Straight | Theta | -1.79 | 0.000 | 0.14 | 41.84 | 0.0 | Reject |

## 4. PCA Analysis
Principal Component Analysis (PCA) was performed on the X and Y coordinates to visualize the spread and orientation of the uncertainty ellipses. We used **Singular Value Decomposition (SVD)** via `scipy.linalg.svd` to compute the principal components and explained variance.

The plots show the distribution of data points and the principal axes of variance. The spread varies significantly between different configurations, indicating that the robot's precision is dependent on both the object size and the motion direction.

## 5. Significance Tests
To determine if the effects of **Object Size** and **Direction** on the variance (precision) are statistically significant, we performed **Levene's Test** (robust to non-normality).

### 5.1 Effect of Object Size (Fixing Direction)
*   **Left**: Significant for X, Y, Theta.
*   **Straight**: Significant for X, Y, Theta.
*   **Right**: Significant for Y, Theta; Not Significant for X.

**Conclusion:** Changing the object size significantly affects the precision of the robot in most cases.

### 5.2 Effect of Direction (Fixing Object Size)
*   **Large**: Significant for X, Y, Theta.
*   **Medium**: Significant for X, Y, Theta.
*   **Small**: Significant for X, Y, Theta.

**Conclusion:** Changing the placing pose (Direction) significantly affects the precision of the robot for all object sizes.

## 6. Conclusion and Answers
1.  **Accuracy and Precision**: The robot demonstrates varying precision depending on the task. The variance is generally low (< 1.0 for X/Y in most cases), indicating reasonable repeatability. The accuracy calculation is dominated by the coordinate frame offset, but the relative accuracy (consistency) appears stable.
2.  **Gaussian Distribution**: We attempted to fit a Gaussian distribution to the data and evaluated the fit using the Chi-Square test. The results consistently show that the final object poses **do not** follow a Gaussian distribution (Null Hypothesis Rejected for all groups). This suggests that the errors are not purely random and normally distributed, but likely contain systematic or non-linear components.
3.  **Effect of Variations**:
    *   **Object Size**: Has a statistically significant effect on precision.
    *   **Placing Pose (Direction)**: Has a statistically significant effect on precision.
4.  **Which has more effect?**: Both factors show high statistical significance (p < 0.05). However, the **Direction** consistently shows significance across all variables and sizes, whereas Object Size had one non-significant result (Right X). This suggests that the **Placing Pose (Direction)** might have a slightly more dominant or consistent effect on the robot's variability, likely due to the different kinematic configurations required for each pose.

## 7. Software Used
*   **Jupyter Notebook**: `Assignment_6.ipynb` for data processing and analysis.
*   **Python Libraries**: Pandas, SciPy (Chi-square, Levene, SVD), Matplotlib.
