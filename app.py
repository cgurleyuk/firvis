import streamlit as st
import numpy as np
import scipy.signal as signal
import matplotlib.pyplot as plt
import schemdraw
import schemdraw.dsp as dsp

st.set_page_config(page_title="FIR Filter Visualization", layout="wide")

st.title("FIR Filter Visualization")

# Sidebar for controls
with st.sidebar:
    st.header("Filter Configuration")
    
    # Number of taps slider
    num_taps = st.slider("Number of Taps", min_value=1, max_value=10, value=3, step=1)
    
    st.subheader("Coefficients")
    coefficients = []
    
    # Initialize session state for coefficients if needed
    if 'coeffs' not in st.session_state:
        st.session_state.coeffs = {}

    # Dynamic sliders for coefficients
    for i in range(num_taps):
        key = f"b_{i}"
        
        # Default value logic
        default_val = 0.0
        if num_taps == 3:
            if i == 0: default_val = 0.25
            elif i == 1: default_val = 0.5
            elif i == 2: default_val = 0.25
        elif i == num_taps // 2:
             default_val = 1.0
             
        # Initialize specific coefficient in session state if not present
        if key not in st.session_state.coeffs:
            st.session_state.coeffs[key] = default_val
            
        # Ensure widget keys are initialized in session state
        if f"slider_{key}" not in st.session_state:
            st.session_state[f"slider_{key}"] = st.session_state.coeffs[key]
        if f"num_{key}" not in st.session_state:
            st.session_state[f"num_{key}"] = st.session_state.coeffs[key]

        # Callbacks to sync slider and number input
        def update_slider(k=key):
            val = st.session_state[f"num_{k}"]
            st.session_state.coeffs[k] = val
            st.session_state[f"slider_{k}"] = val

        def update_num(k=key):
            val = st.session_state[f"slider_{k}"]
            st.session_state.coeffs[k] = val
            st.session_state[f"num_{k}"] = val

        # Compact layout: Label | Slider | Number
        c1, c2, c3 = st.columns([1, 3, 1])
        
        with c1:
            st.markdown(f"**b[{i}]**")
            
        with c2:
            st.slider(
                f"Slider for b[{i}]", 
                min_value=-2.0, 
                max_value=2.0, 
                step=0.01, 
                key=f"slider_{key}",
                on_change=update_num,
                label_visibility="collapsed"
            )
            
        with c3:
            st.number_input(
                f"Input for b[{i}]", 
                min_value=-2.0, 
                max_value=2.0, 
                step=0.01, 
                key=f"num_{key}",
                on_change=update_slider,
                label_visibility="collapsed"
            )
            
        coefficients.append(st.session_state.coeffs[key])

    coefficients = np.array(coefficients)

def draw_fir_structure(num_taps, coefficients):
    d = schemdraw.Drawing()
    d.config(fontsize=12)
    
    # Input - Extended length
    d += dsp.Line().right().length(2.5).label('x[n]', loc='left')
    # d += dsp.Dot()
    
    # Top rail (Delays) and Taps
    delays = []
    tap_lines = [] # Store the vertical lines below the amps

    def get_color(val):
        return 'lightgray' if abs(val) < 1e-6 else 'black'

    # First tap (b0) - no delay
    val0 = coefficients[0]
    color0 = get_color(val0)
    
    d.push()
    d += dsp.Line().down().length(1.5).color(color0)
    d += dsp.Arrow().down().length(0.5).color(color0)
    d += (b0 := dsp.Amp().label(f'$b_0 = {val0:.2f}$', color=color0).color(color0))
    if num_taps > 1:
        d += (l0 := dsp.Arrow().down().length(0.5).color(color0))
    else:
        d += (l0 := dsp.Line().down().length(0.5).color(color0))
    tap_lines.append(l0)
    d.pop()
    
    # Subsequent taps
    for i in range(1, num_taps):
        val = coefficients[i]
        color = get_color(val)
        
        d += dsp.Arrow().right().length(1.5)
        d += (z := dsp.Square(label='$z^{-1}$'))
        delays.append(z)
        d += dsp.Line().right().length(1.5)
        # d += dsp.Dot()
        
        d.push()
        d += dsp.Line().down().length(1.5).color(color)
        d += dsp.Arrow().down().length(0.5).color(color)
        d += (b := dsp.Amp().label(f'$b_{i} = {val:.2f}$', color=color).color(color))
        d += (l := dsp.Arrow().down().length(0.5).color(color))
        tap_lines.append(l)
        d.pop()

    # Bottom rail (Summation)
    adders = []
    last_adder = None
    
    for i, tap_line in enumerate(tap_lines):
        # Go to bottom of the tap line
        # We start drawing from the end of the vertical line
        
        if i == 0:
            # First term
            if num_taps > 1:
                 # Place adder at the end of the tap line
                 d += (s := dsp.Sum().anchor('N').at(tap_line.end))
                 last_adder = s
                 adders.append(s)
            else:
                 # Single tap, just output
                 d += dsp.Line().down().length(0.5).at(tap_line.end)
                 d += dsp.Arrow().right().length(1).label('y[n]', loc='right')
        else:
            # Subsequent terms
            d += (s := dsp.Sum().anchor('N').at(tap_line.end))
            
            # Connect previous adder to this one
            d += dsp.Arrow().right().at(last_adder.E).to(s.W)
            
            last_adder = s
            adders.append(s)
            
    if num_taps > 1:
        d += dsp.Arrow().right().at(last_adder.E).length(1).label('y[n]', loc='right')

    return d

# Main area for plots
if len(coefficients) > 0:
    
    # Structure Visualization
    st.subheader("Filter Structure")
    try:
        struct_fig = draw_fir_structure(num_taps, coefficients)
        # schemdraw draws to matplotlib figure by default when using draw() or just getting the figure
        # schemdraw.Drawing.draw() returns a schemdraw.Figure wrapper, we need the .fig attribute (matplotlib Figure)
        schem_fig = struct_fig.draw()
        st.pyplot(schem_fig.fig)
    except Exception as e:
        st.error(f"Could not draw structure: {e}")

    col_top1, col_top2 = st.columns(2)
    
    # 1. Impulse Response
    with col_top1:
        st.subheader("Impulse Response")
        fig_imp, ax_imp = plt.subplots(figsize=(6, 4))
        
        # Pad to 10 samples for visualization
        impulse_vis = np.zeros(10)
        impulse_vis[:len(coefficients)] = coefficients
        
        # Use basefmt=" " to hide the red baseline
        ax_imp.stem(range(10), impulse_vis, basefmt=" ")
        ax_imp.set_xlabel("Sample (n)")
        ax_imp.set_ylabel("Amplitude")
        ax_imp.set_title("Filter Coefficients (b)")
        ax_imp.set_xticks(range(10)) # Ensure all 10 ticks are shown
        ax_imp.grid(True)
        st.pyplot(fig_imp)

    # 2. Step Response
    with col_top2:
        st.subheader("Step Response")
        fig_step, ax_step = plt.subplots(figsize=(6, 4))
        
        # Calculate step response (cumulative sum of impulse response)
        # We'll show it for a reasonable duration, e.g., 20 samples to see settling
        step_response = np.cumsum(np.pad(coefficients, (0, 20-len(coefficients)), 'constant'))
        
        ax_step.step(range(len(step_response)), step_response, where='post')
        ax_step.set_xlabel("Sample (n)")
        ax_step.set_ylabel("Amplitude")
        ax_step.set_title("Step Response")
        
        # Dynamic scaling with minimum range of [-0.1, 1.1]
        min_step = np.min(step_response)
        max_step = np.max(step_response)
        y_min_step = min(-0.1, min_step - 0.1)
        y_max_step = max(1.1, max_step + 0.1)
        ax_step.set_ylim([y_min_step, y_max_step])
        
        ax_step.grid(True)
        st.pyplot(fig_step)

    # Calculate Frequency Response
    # w is frequency in rad/sample (0 to pi)
    w, h = signal.freqz(coefficients, [1])
    
    # Frequency axis in normalized frequency (x pi rad/sample)
    freq_norm = w / np.pi

    # 3. Frequency Response (Magnitude and Phase)
    st.subheader("Frequency Response")
    col_mid1, col_mid2 = st.columns(2)

    with col_mid1:
        fig_mag, ax_mag = plt.subplots(figsize=(6, 4))
        mag_db = 20 * np.log10(abs(h) + 1e-12)
        ax_mag.plot(freq_norm, mag_db) # Avoid log(0)
        ax_mag.set_title("Magnitude Response")
        ax_mag.set_xlabel("Normalized Frequency (×π rad/sample)")
        ax_mag.set_ylabel("Magnitude (dB)")
        
        # Dynamic scaling logic
        min_val = np.min(mag_db)
        max_val = np.max(mag_db)
        y_min = max(-50, min_val - 5)
        y_max = max(0, max_val + 5)
        ax_mag.set_ylim([y_min, y_max])
        
        ax_mag.grid(True)
        st.pyplot(fig_mag)

    with col_mid2:
        fig_phase, ax_phase = plt.subplots(figsize=(6, 4))
        phase = np.unwrap(np.angle(h))
        ax_phase.plot(freq_norm, phase)
        ax_phase.set_title("Phase Response")
        ax_phase.set_xlabel("Normalized Frequency (×π rad/sample)")
        ax_phase.set_ylabel("Phase (radians)")
        
        # Dynamic scaling with minimum range of [-2pi, 2pi]
        min_ph = np.min(phase)
        max_ph = np.max(phase)
        y_min_ph = min(-2*np.pi, min_ph - 1)
        y_max_ph = max(2*np.pi, max_ph + 1)
        ax_phase.set_ylim([y_min_ph, y_max_ph])
        
        ax_phase.grid(True)
        st.pyplot(fig_phase)

    # 4. Group Delay
    st.subheader("Group Delay")
    try:
        w_gd, gd = signal.group_delay((coefficients, [1]), w=w)
        fig_gd, ax_gd = plt.subplots(figsize=(10, 4))
        ax_gd.plot(w_gd / np.pi, gd)
        ax_gd.set_title("Group Delay")
        ax_gd.set_xlabel("Normalized Frequency (×π rad/sample)")
        ax_gd.set_ylabel("Group Delay (samples)")
        
        # Dynamic scaling with minimum range based on taps
        min_gd = np.min(gd)
        max_gd = np.max(gd)
        y_min_gd = min(-num_taps, min_gd - 0.5)
        y_max_gd = max(num_taps, max_gd + 0.5)
        ax_gd.set_ylim([y_min_gd, y_max_gd])
        
        ax_gd.grid(True)
        st.pyplot(fig_gd)
    except Exception as e:
        st.error(f"Could not calculate group delay: {e}")

else:
    st.warning("No coefficients selected.")
