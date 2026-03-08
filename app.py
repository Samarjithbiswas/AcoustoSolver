"""
AcoustoSolver — Interactive Streamlit Application
==================================================

A web-based interface for designing acoustic metamaterial unit cells,
computing band structures, running wave propagation simulations,
and exploring topological phases.

Launch:
    streamlit run app.py

Author: Samarjith Biswas, PhD
"""

import math
import numpy as np

try:
    import streamlit as st
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
except ImportError:
    raise ImportError(
        "Streamlit and Plotly are required for the app. "
        "Install with: pip install streamlit plotly"
    )

from acoustosolver.core.unit_cell import SquareCell, HexagonalCell
from acoustosolver.core.band_structure import BandStructureSolver
from acoustosolver.core.wave_propagation import (
    WavePropagationFDTD,
    SimulationConfig,
    SourceType,
    BoundaryType,
)
from acoustosolver.core.materials import MaterialDatabase

# ─── Page Configuration ─────────────────────────────────────────────
st.set_page_config(
    page_title="AcoustoSolver — Acoustic Metamaterial Simulator",
    page_icon="🔊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    
    .main-header h1 {
        color: #f1f5f9;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
    }
    
    .main-header p {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 0.5rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
    }
    
    .metric-card h3 {
        color: #a5b4fc;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.3rem;
    }
    
    .metric-card .value {
        color: #f1f5f9;
        font-size: 1.8rem;
        font-weight: 700;
    }
    
    .bandgap-badge {
        display: inline-block;
        background: linear-gradient(90deg, #f59e0b, #d97706);
        color: #1e293b;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    .info-box {
        background: rgba(99, 102, 241, 0.1);
        border-left: 4px solid #6366f1;
        padding: 1rem 1.5rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    
    div[data-testid="stSidebar"] {
         background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
    }
    
    div[data-testid="stSidebar"] .stMarkdown h1,
    div[data-testid="stSidebar"] .stMarkdown h2,
    div[data-testid="stSidebar"] .stMarkdown h3 {
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# ─── Header ──────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🔊 AcoustoSolver</h1>
    <p>Real-Time Acoustic Metamaterial Simulator · Physics-Informed Neural Networks</p>
</div>
""", unsafe_allow_html=True)


# ─── Initialize Database ────────────────────────────────────────────
db = MaterialDatabase()


# ─── Sidebar Controls ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Simulation Controls")
    
    mode = st.selectbox(
        "Simulation Mode",
        [
            "📊 Band Structure (PWE)",
            "🌊 Wave Propagation (FDTD)",
            "🔗 SSH Model (Topological)",
        ],
        index=0,
    )
    
    st.markdown("---")
    
    if "Band Structure" in mode or "SSH" in mode:
        st.markdown("### 🔷 Unit Cell Parameters")
        
        lattice_type = st.selectbox(
            "Lattice Type",
            ["Square", "Hexagonal"],
            index=0,
        )
        
        lattice_constant = st.slider(
            "Lattice Constant (mm)",
            min_value=1.0,
            max_value=50.0,
            value=10.0,
            step=0.5,
            help="Size of the unit cell in millimeters",
        )
        lattice_constant_m = lattice_constant / 1000.0
        
        filling_fraction = st.slider(
            "Filling Fraction",
            min_value=0.05,
            max_value=0.70,
            value=0.30,
            step=0.01,
            help="Volume fraction of inclusion material",
        )
        
        st.markdown("### 🧱 Materials")
        
        host_key = st.selectbox(
            "Host (Matrix)",
            db.list_materials(),
            index=db.list_materials().index("epoxy"),
        )
        
        inclusion_key = st.selectbox(
            "Inclusion (Scatterer)",
            db.list_materials(),
            index=db.list_materials().index("steel"),
        )
        
        if "SSH" in mode:
            st.markdown("### 🔗 SSH Parameters")
            t1 = st.slider("t₁ (Intra-cell coupling)", 0.1, 3.0, 1.0, 0.05)
            t2 = st.slider("t₂ (Inter-cell coupling)", 0.1, 3.0, 0.5, 0.05)
            
            phase = "Topological (π)" if t2 > t1 else "Trivial (0)"
            st.info(f"**Zak Phase:** {phase}")
        
        n_bands = st.slider("Number of Bands", 2, 12, 6)
        n_kpoints = st.slider("k-points Resolution", 30, 200, 100)
    
    else:  # Wave propagation
        st.markdown("### 🌊 FDTD Parameters")
        
        grid_size = st.slider("Grid Resolution", 50, 400, 150, step=10)
        source_freq = st.slider(
            "Source Frequency (kHz)",
            0.5, 50.0, 5.0, 0.5,
        )
        total_time_ms = st.slider(
            "Simulation Time (ms)",
            0.5, 10.0, 3.0, 0.5,
        )
        
        add_crystal = st.checkbox("Add Phononic Crystal", value=True)
        if add_crystal:
            n_cells = st.slider("Crystal Size (cells)", 2, 10, 5)
            pc_filling = st.slider("PC Filling Fraction", 0.1, 0.5, 0.3, 0.05)
        
        source_type = st.selectbox(
            "Source Type",
            ["Point Source", "Plane Wave"],
            index=0,
        )
    
    st.markdown("---")
    
    run_button = st.button("🚀 Run Simulation", type="primary", use_container_width=True)
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; color:#94a3b8; font-size:0.8rem;">
        <strong>AcoustoSolver v1.0</strong><br>
        Samarjith Biswas, PhD<br>
        University of Arizona · NewFoS
    </div>
    """, unsafe_allow_html=True)


# ─── Main Content ────────────────────────────────────────────────────
if run_button:
    
    # ═══════════════════════════════════════════════════════════════
    # BAND STRUCTURE MODE
    # ═══════════════════════════════════════════════════════════════
    if "Band Structure" in mode:
        with st.spinner("Computing band structure..."):
            host = db.get(host_key)
            inc = db.get(inclusion_key)
            
            CellClass = SquareCell if lattice_type == "Square" else HexagonalCell
            cell = CellClass(
                lattice_constant=lattice_constant_m,
                host_material=host,
                inclusion_material=inc,
                filling_fraction=filling_fraction,
            )
            
            solver = BandStructureSolver(
                cell,
                n_bands=n_bands,
                n_kpoints=n_kpoints,
                n_plane_waves=5,
            )
            result = solver.solve()
        
        # ─── Results Display ─────────────────────────────────────
        st.success(f"✅ Computed {result.n_bands} bands across {result.n_kpoints} k-points")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Bands Computed</h3>
                <div class="value">{result.n_bands}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Bandgaps Found</h3>
                <div class="value">{len(result.bandgaps)}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            imp = cell.impedance_contrast
            st.markdown(f"""
            <div class="metric-card">
                <h3>Impedance Contrast</h3>
                <div class="value">{imp:.1f}×</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            f_max = result.max_frequency
            if f_max > 1e6:
                f_str = f"{f_max/1e6:.1f} MHz"
            elif f_max > 1e3:
                f_str = f"{f_max/1e3:.1f} kHz"
            else:
                f_str = f"{f_max:.0f} Hz"
            st.markdown(f"""
            <div class="metric-card">
                <h3>Max Frequency</h3>
                <div class="value">{f_str}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # ─── Band Structure Plot ─────────────────────────────────
        from acoustosolver.viz.plotting import plot_band_structure_plotly
        fig = plot_band_structure_plotly(result, show_bandgaps=True)
        st.plotly_chart(fig, use_container_width=True)
        
        # ─── Bandgap Details ─────────────────────────────────────
        if result.bandgaps:
            st.markdown("### 🟡 Bandgap Analysis")
            for i, gap in enumerate(result.bandgaps):
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Lower Edge", f"{gap.lower_freq:.1f} Hz")
                with col_b:
                    st.metric("Upper Edge", f"{gap.upper_freq:.1f} Hz")
                with col_c:
                    st.metric("Relative Width", f"{gap.relative_width:.2%}")
        else:
            st.info("No complete bandgaps found. Try increasing impedance contrast or adjusting filling fraction.")
        
        # ─── Unit Cell Visualization ─────────────────────────────
        st.markdown("### 🔷 Unit Cell Geometry")
        col_geo1, col_geo2 = st.columns([1, 1])
        
        with col_geo1:
            geometry = cell.generate_geometry_grid(resolution=100)
            fig_geo = go.Figure(data=go.Heatmap(
                z=geometry.T,
                colorscale=[[0, "#e0f2fe"], [1, "#6366f1"]],
                showscale=False,
            ))
            fig_geo.update_layout(
                title=f"{lattice_type} Lattice Unit Cell",
                template="plotly_dark",
                height=350,
                yaxis=dict(scaleanchor="x"),
            )
            st.plotly_chart(fig_geo, use_container_width=True)
        
        with col_geo2:
            st.markdown(f"""
            <div class="info-box">
                <strong>Material Properties</strong><br><br>
                <strong>Host:</strong> {host.name}<br>
                • Density: {host.density:.0f} kg/m³<br>
                • Speed of sound: {host.speed_of_sound:.0f} m/s<br>
                • Impedance: {host.impedance:.0f} Rayl<br><br>
                <strong>Inclusion:</strong> {inc.name}<br>
                • Density: {inc.density:.0f} kg/m³<br>
                • Speed of sound: {inc.speed_of_sound:.0f} m/s<br>
                • Impedance: {inc.impedance:.0f} Rayl
            </div>
            """, unsafe_allow_html=True)
    
    # ═══════════════════════════════════════════════════════════════
    # SSH MODEL MODE
    # ═══════════════════════════════════════════════════════════════
    elif "SSH" in mode:
        with st.spinner("Computing SSH band structure..."):
            host = db.get(host_key)
            inc = db.get(inclusion_key)
            
            cell = SquareCell(
                lattice_constant=lattice_constant_m,
                host_material=host,
                inclusion_material=inc,
                filling_fraction=filling_fraction,
            )
            
            solver = BandStructureSolver(cell, n_bands=2)
            result = solver.solve_ssh_1d(t1=t1, t2=t2, n_kpoints=n_kpoints)
            zak_phase = solver.compute_zak_phase(t1=t1, t2=t2)
        
        st.success("✅ SSH model computed successfully")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            phase_str = "Topological (π)" if zak_phase > 1.5 else "Trivial (0)"
            st.markdown(f"""
            <div class="metric-card">
                <h3>Zak Phase</h3>
                <div class="value">{phase_str}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>t₂/t₁ Ratio</h3>
                <div class="value">{t2/t1:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            gap_str = f"{result.bandgaps[0].width:.3f}" if result.bandgaps else "0"
            st.markdown(f"""
            <div class="metric-card">
                <h3>Bandgap Width</h3>
                <div class="value">{gap_str}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            gap_center = f"{result.bandgaps[0].center:.3f}" if result.bandgaps else "—"
            st.markdown(f"""
            <div class="metric-card">
                <h3>Gap Center</h3>
                <div class="value">{gap_center}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # SSH Band Structure
        fig_ssh = go.Figure()
        
        fig_ssh.add_trace(go.Scatter(
            x=result.k_distances,
            y=result.frequencies[:, 0],
            mode="lines",
            name="Lower Band (Acoustic)",
            line=dict(color="#6366f1", width=3),
        ))
        fig_ssh.add_trace(go.Scatter(
            x=result.k_distances,
            y=result.frequencies[:, 1],
            mode="lines",
            name="Upper Band (Optical)",
            line=dict(color="#06b6d4", width=3),
        ))
        
        if result.bandgaps:
            gap = result.bandgaps[0]
            fig_ssh.add_hrect(
                y0=gap.lower_freq, y1=gap.upper_freq,
                fillcolor="#fbbf24", opacity=0.15,
                annotation_text=f"Bandgap ({gap.width:.3f})",
            )
        
        fig_ssh.update_layout(
            title=f"SSH Model Dispersion — t₁={t1:.2f}, t₂={t2:.2f}",
            xaxis_title="Wave Vector k",
            yaxis_title="Energy",
            template="plotly_dark",
            height=500,
        )
        st.plotly_chart(fig_ssh, use_container_width=True)
        
        # Topological explanation
        if zak_phase > 1.5:
            st.markdown("""
            <div class="info-box">
                <strong>🟢 Topological Phase Detected!</strong><br>
                The Zak phase is π, indicating a non-trivial topological phase. 
                This system supports <strong>topologically protected edge states</strong> 
                at boundaries between topological and trivial regions. 
                These edge modes are robust against disorder and defects, 
                making them ideal for acoustic waveguiding applications.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="info-box">
                <strong>⚪ Trivial Phase</strong><br>
                The Zak phase is 0, indicating a trivially gapped system. 
                No topologically protected edge states exist. 
                Increase t₂/t₁ above 1.0 to enter the topological phase.
            </div>
            """, unsafe_allow_html=True)
    
    # ═══════════════════════════════════════════════════════════════
    # WAVE PROPAGATION MODE
    # ═══════════════════════════════════════════════════════════════
    elif "Wave" in mode:
        with st.spinner("Running FDTD simulation..."):
            src_type = (
                SourceType.POINT if source_type == "Point Source"
                else SourceType.PLANE_WAVE
            )
            
            config = SimulationConfig(
                grid_size=(grid_size, grid_size),
                domain_size=(0.5, 0.5),
                total_time=total_time_ms / 1000.0,
                source_frequency=source_freq * 1000.0,
                source_position=(0.1, 0.25),
                source_type=src_type,
                boundary=BoundaryType.PML,
            )
            
            solver = WavePropagationFDTD(config)
            
            if add_crystal:
                solver.create_phononic_crystal(
                    n_cells_x=n_cells,
                    n_cells_y=n_cells,
                    filling_fraction=pc_filling,
                    inclusion_c=5960.0,
                    inclusion_rho=7850.0,
                )
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            total_steps = solver.n_steps
            save_interval = max(1, total_steps // 20)
            
            def progress_callback(wf):
                pct = min(wf.step / total_steps, 1.0)
                progress_bar.progress(pct)
                status_text.text(f"Step {wf.step}/{total_steps} — t = {wf.time*1000:.2f} ms")
            
            snapshots = solver.run(save_every=save_interval, callback=progress_callback)
            progress_bar.progress(1.0)
            status_text.text(f"✅ Completed {total_steps} steps — {len(snapshots)} snapshots")
        
        st.success(f"✅ FDTD simulation complete — {len(snapshots)} snapshots captured")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Time Steps</h3>
                <div class="value">{total_steps:,}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Grid Size</h3>
                <div class="value">{grid_size}²</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>dt</h3>
                <div class="value">{solver.dt*1e6:.2f} µs</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            max_p = max(s.max_pressure for s in snapshots) if snapshots else 0
            st.markdown(f"""
            <div class="metric-card">
                <h3>Peak Pressure</h3>
                <div class="value">{max_p:.1f} Pa</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Snapshot slider
        if snapshots:
            snap_idx = st.slider(
                "Select Snapshot",
                0, len(snapshots) - 1,
                len(snapshots) // 2,
            )
            
            wf = snapshots[snap_idx]
            vmax = max(s.max_pressure for s in snapshots)
            if vmax < 1e-10:
                vmax = 1.0
            
            col_wave1, col_wave2 = st.columns([2, 1])
            
            with col_wave1:
                from acoustosolver.viz.plotting import plot_wave_field_plotly
                fig_wave = plot_wave_field_plotly(wf)
                fig_wave.update_traces(zmin=-vmax, zmax=vmax)
                st.plotly_chart(fig_wave, use_container_width=True)
            
            with col_wave2:
                # Energy density
                fig_energy = go.Figure(data=go.Heatmap(
                    z=wf.energy_density.T,
                    colorscale="Inferno",
                    colorbar=dict(title="Energy"),
                ))
                fig_energy.update_layout(
                    title="Energy Density",
                    template="plotly_dark",
                    height=400,
                    yaxis=dict(scaleanchor="x"),
                )
                st.plotly_chart(fig_energy, use_container_width=True)
                
                st.markdown(f"""
                **Snapshot {snap_idx + 1}/{len(snapshots)}**
                - Time: {wf.time * 1000:.3f} ms
                - Step: {wf.step}
                - Max |p|: {wf.max_pressure:.4f} Pa
                """)

else:
    # ─── Landing Page ────────────────────────────────────────────
    st.markdown("""
    ### Welcome to AcoustoSolver
    
    Configure your simulation parameters in the sidebar and click 
    **🚀 Run Simulation** to get started.
    
    #### Available Modes:
    
    | Mode | Description |
    |------|-------------|
    | 📊 **Band Structure (PWE)** | Compute phononic crystal dispersion relations using the Plane Wave Expansion method |
    | 🌊 **Wave Propagation (FDTD)** | Simulate acoustic waves through metamaterial structures using Finite-Difference Time-Domain |
    | 🔗 **SSH Model (Topological)** | Explore the Su-Schrieffer-Heeger model for topological edge states |
    
    #### Key Features:
    - 🔬 **12+ built-in materials** including phase-change materials (GST) and piezoelectrics
    - 🌐 **Square and hexagonal** lattice topologies
    - 📈 **Automatic bandgap** detection and analysis
    - 🧮 **Zak phase** computation for topological invariant classification
    - 💡 **PML boundaries** for realistic wave absorption
    """)
    
    # Material showcase
    st.markdown("### 🧱 Material Library")
    materials_data = []
    for key in sorted(db.list_materials()):
        mat = db.get(key)
        materials_data.append({
            "Material": mat.name,
            "Density (kg/m³)": f"{mat.density:.0f}",
            "Sound Speed (m/s)": f"{mat.speed_of_sound:.0f}",
            "Impedance (MRayl)": f"{mat.impedance/1e6:.2f}",
            "Category": mat.category,
        })
    st.dataframe(materials_data, use_container_width=True, hide_index=True)
