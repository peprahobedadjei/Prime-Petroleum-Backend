# routers/simulation.py
from fastapi import APIRouter, Depends, HTTPException
from core.auth import get_current_user
from services.simulation_service import run_simulation
from models.schemas import SimulationInput, SimulationResult

router = APIRouter(prefix="/simulation", tags=["Simulation"])


@router.post("/run", response_model=SimulationResult)
async def run_reservoir_simulation(
    params: SimulationInput,
    current_user: dict = Depends(get_current_user),
):
    """
    Run a 1-D two-phase (oil-water) finite-difference reservoir simulation.

    Returns:
    - time series of oil production and water cut
    - final pressure and saturation maps (for 2-D visualisation in app)
    - recovery factor and breakthrough day

    The Flutter app renders these as charts and heatmaps.
    """
    try:
        result = run_simulation(params)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.get("/presets")
async def get_presets(current_user: dict = Depends(get_current_user)):
    """Return pre-built simulation scenarios for education."""
    return {
        "presets": [
            {
                "name": "Light Oil Reservoir",
                "description": "High porosity, good permeability – ideal conditions",
                "params": {
                    "porosity": 0.28,
                    "permeability": 500.0,
                    "initial_pressure": 300.0,
                    "water_saturation": 0.15,
                    "oil_viscosity": 1.5,
                    "water_viscosity": 1.0,
                    "time_steps": 30,
                    "grid_size": 20,
                },
            },
            {
                "name": "Heavy Oil Reservoir",
                "description": "High viscosity oil – challenging production",
                "params": {
                    "porosity": 0.22,
                    "permeability": 80.0,
                    "initial_pressure": 200.0,
                    "water_saturation": 0.25,
                    "oil_viscosity": 50.0,
                    "water_viscosity": 1.0,
                    "time_steps": 30,
                    "grid_size": 20,
                },
            },
            {
                "name": "Tight Sandstone",
                "description": "Low permeability – requires stimulation",
                "params": {
                    "porosity": 0.12,
                    "permeability": 5.0,
                    "initial_pressure": 400.0,
                    "water_saturation": 0.30,
                    "oil_viscosity": 3.0,
                    "water_viscosity": 1.0,
                    "time_steps": 40,
                    "grid_size": 20,
                },
            },
        ]
    }
