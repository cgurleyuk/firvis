# FIR Filter Visualization

A Streamlit application to visualize Finite Impulse Response (FIR) filters. This tool allows you to design FIR filters by adjusting coefficients and visualizing their responses in real-time.

## Features

-   **Interactive Design**:
    -   Adjust number of taps (1-10).
    -   Control individual coefficients using synchronized sliders and numerical inputs.
-   **Visualizations**:
    -   **Filter Structure**: Dynamic schematic diagram (using `schemdraw`) showing the Direct Form structure.
    -   **Impulse Response**: Stem plot of the filter coefficients.
    -   **Step Response**: Plot of the filter's response to a unit step input.
    -   **Frequency Response**: Magnitude (dB) and Phase (radians) plots.
    -   **Group Delay**: Plot of the group delay in samples.
-   **Dynamic Scaling**: Plots automatically adjust their scales to best fit the data while maintaining sensible minimum ranges.

## Installation

This project uses `uv` for dependency management, but can also be installed using standard `pip`.

### Using `uv` (Recommended)

1.  **Install uv**:
    ```bash
    pip install uv
    ```
2.  **Install dependencies**:
    ```bash
    uv sync
    ```

### Using `pip`

1.  **Create a virtual environment**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```
2.  **Install dependencies**:
    ```bash
    pip install streamlit numpy scipy matplotlib schemdraw
    ```

## Usage

Run the application using Streamlit:

```bash
# If using uv
uv run streamlit run app.py

# If using standard pip/venv
streamlit run app.py
```

The application will open in your default web browser.