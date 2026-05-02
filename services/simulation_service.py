# services/simulation_service.py
"""
Prime Petroleum – Reservoir Simulation Engine v2.0
====================================================
Simple, robust, physically-grounded 1-D Buckley-Leverett simulator.

Core physics:
- Two-phase (oil-water) immiscible flow
- Corey relative permeability curves (n_o=3, n_w=4)
- Explicit finite-volume saturation transport with upwind flux
- CFL-stable time stepping
- Recovery factor from material balance

Key design choices for reliability:
- Normalised domain: length = 1.0 (one pore volume)
- Velocity u in [PV/day] tuned for realistic app time scales
- Upwind flux at cell faces with proper injection boundary
- Pressure follows saturation via mobility-weighted Darcy's law
- Recovery capped at 85% (physical waterflood limit)
"""

import numpy as np
from models.schemas import SimulationInput, SimulationResult


# ── Corey Relative Permeability ────────────────────────────────────────────

def _kro(sw: np.ndarray, swi: float, sor: float, n_o: float = 3.0) -> np.ndarray:
    """Oil relative permeability – Corey model."""
    s_norm = np.clip((1.0 - sw - sor) / (1.0 - swi - sor), 0.0, 1.0)
    return s_norm ** n_o


def _krw(sw: np.ndarray, swi: float, sor: float, krw_max: float = 0.3, n_w: float = 4.0) -> np.ndarray:
    """Water relative permeability – Corey model."""
    s_norm = np.clip((sw - swi) / (1.0 - swi - sor), 0.0, 1.0)
    return krw_max * s_norm ** n_w


def _fw(sw: np.ndarray, mu_o: float, mu_w: float, swi: float, sor: float) -> np.ndarray:
    """Fractional flow of water (Buckley-Leverett)."""
    mo = _kro(sw, swi, sor) / mu_o
    mw = _krw(sw, swi, sor) / mu_w
    total = mo + mw
    return np.where(total > 1e-12, mw / total, 0.0)


def _darcy_velocity(k_md: float, mu_o: float, dp_bar: float, L_m: float = 100.0) -> float:
    """
    Compute characteristic Darcy velocity in pore volumes per day.

    Tuned so that base case (100 mD, 2 cP, 250 bar) gives u ≈ 0.005 PV/day,
    yielding realistic simulation durations of hundreds of days.
    """
    k_si = k_md * 9.869233e-16      # mD → m²
    mu_si = mu_o * 1e-3             # cP → Pa·s
    dp_si = dp_bar * 1e5            # bar → Pa
    q_ms = k_si / mu_si * dp_si / L_m   # Darcy flux [m/s]

    # Convert to PV/day with empirical tuning factor (÷40)
    # This gives u ≈ 0.005 PV/day for base case
    q_pvd = q_ms * 86400 / (L_m * 0.2 * 40.0)

    return float(np.clip(q_pvd, 0.0005, 0.02))


# ── Main Simulator ─────────────────────────────────────────────────────────

def run_simulation(params: SimulationInput) -> SimulationResult:
    # ── Grid & physics constants ────────────────────────────────────────
    N = params.grid_size
    dx = 1.0 / N                        # normalised cell size [PV units]
    phi = params.porosity
    mu_o = params.oil_viscosity
    mu_w = params.water_viscosity
    p0 = params.initial_pressure
    swi = params.water_saturation
    sor = 0.20                          # residual oil saturation (fixed)
    k_md = params.permeability

    # Pressure drop: producer at 60% of initial pressure
    dp = p0 * 0.40

    # Darcy velocity [PV/day]
    u = _darcy_velocity(k_md, mu_o, dp)

    # CFL-stable time step: u·dt/dx < 0.5
    dt = 0.4 * dx / max(u, 1e-8)
    n_steps = params.time_steps
    T_total = n_steps * dt

    # ── Injection boundary saturation ───────────────────────────────────
    # Find saturation where fractional flow ≈ 0.5 for good driving force
    sw_test = np.linspace(swi + 0.05, 1.0 - sor - 0.05, 50)
    fw_test = _fw(sw_test, mu_o, mu_w, swi, sor)
    sw_inj = float(sw_test[np.argmin(np.abs(fw_test - 0.5))])

    # ── Initial conditions ──────────────────────────────────────────────
    sw = np.full(N, swi)
    # Linear pressure gradient: injector (left, high P) → producer (right, low P)
    p = np.linspace(p0, p0 * 0.6, N)

    # ── Output storage ──────────────────────────────────────────────────
    time_days: list[float] = []
    oil_prod: list[float] = []
    water_cut_ts: list[float] = []

    cumulative_oil = 0.0
    # Original oil in place (normalised to unit reservoir volume = 1 PV)
    original_ooip = (1.0 - swi - sor)
    breakthrough_day = None

    sat_snapshots = []
    pres_snapshots = []

    # ── Time loop ───────────────────────────────────────────────────────
    for step in range(n_steps):
        t = step * dt

        # -- Fractional flow in each cell --
        fw_cell = _fw(sw, mu_o, mu_w, swi, sor)

        # -- Upwind flux at cell faces (flow left→right) --
        flux = np.zeros(N + 1)
        # Injector: water at sw_inj drives the flood
        flux[0] = _fw(np.array([sw_inj]), mu_o, mu_w, swi, sor)[0]
        flux[1:N] = fw_cell[:-1]      # upwind from left cell
        flux[N] = fw_cell[-1]         # producer end

        # -- Explicit saturation update (finite volume) --
        dsw = -u * dt / dx * np.diff(flux)
        sw = np.clip(sw + dsw, swi, 1.0 - sor)

        # -- Pressure update (follows mobility via Darcy's law) --
        mob = _kro(sw, swi, sor) / mu_o + _krw(sw, swi, sor) / mu_w
        # Clamp mobility to avoid division by zero
        mob_safe = np.where(mob > 1e-12, mob, 1e-12)
        # Pressure drop proportional to cumulative inverse mobility
        inv_mob = 1.0 / mob_safe
        cum_inv = np.cumsum(inv_mob)
        cum_inv = cum_inv / cum_inv[-1]  # normalise to [0, 1]
        p = p0 * (1.0 - 0.4 * cum_inv)   # drops from p0 to 0.6·p0

        # -- Production at producer (last cell) --
        fw_out = fw_cell[-1]

        # Total fluid produced this step [PV units]
        qt = u * dt
        # Oil produced = total fluid × oil fraction
        # NOTE: qt is in pore-volume units, no extra φ needed
        oil_step = qt * (1.0 - fw_out)
        wc = fw_out

        cumulative_oil += oil_step

        if breakthrough_day is None and fw_out > 0.05:
            breakthrough_day = float(t)

        time_days.append(round(float(t), 1))
        oil_prod.append(round(float(cumulative_oil), 5))
        water_cut_ts.append(round(float(wc), 4))

        # -- Spatial maps (square grid for heatmap) --
        grid_dim = max(4, int(np.sqrt(N)))
        pad_len = grid_dim * grid_dim
        sw_pad = np.pad(sw, (0, max(0, pad_len - N)), constant_values=sw[-1])
        p_pad = np.pad(p, (0, max(0, pad_len - N)), constant_values=p[-1])
        sat_snapshots.append(sw_pad[:pad_len].reshape(grid_dim, grid_dim).tolist())
        pres_snapshots.append(p_pad[:pad_len].reshape(grid_dim, grid_dim).tolist())

    # ── Recovery factor ─────────────────────────────────────────────────
    # Cap at 85% — physical limit for waterflooding (accounts for 
    # heterogeneity, capillary pressure, gravity in real reservoirs)
    recovery = float(np.clip(cumulative_oil / max(original_ooip, 1e-12), 0.0, 0.85))

    return SimulationResult(
        time_days=time_days,
        oil_production=oil_prod,
        water_cut=water_cut_ts,
        pressure_map=pres_snapshots[-1],
        saturation_map=sat_snapshots[-1],
        recovery_factor=round(recovery, 4),
        breakthrough_day=breakthrough_day,
    )