import asyncio

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.ingestion.simulated import SimulatedAdapter

router = APIRouter(prefix="/api/simulation", tags=["simulation"])


class SimulationStartIn(BaseModel):
    interval_seconds: int = 5


class SimState:
    task: asyncio.Task | None = None
    generated: int = 0


async def _loop(app, interval_seconds: int):
    adapter = SimulatedAdapter()
    while True:
        try:
            [message] = adapter.fetch()
            app.state.pipeline.process(message)
            app.state.sim_state.generated += 1
        except Exception:
            pass
        await asyncio.sleep(interval_seconds)


@router.post("/start")
async def start_simulation(payload: SimulationStartIn, request: Request):
    sim = request.app.state.sim_state
    if sim.task is not None and not sim.task.done():
        raise HTTPException(status_code=409, detail="Simulation already running")
    sim.task = asyncio.create_task(_loop(request.app, payload.interval_seconds))
    return {"running": True}


@router.post("/stop")
async def stop_simulation(request: Request):
    sim = request.app.state.sim_state
    if sim.task is None or sim.task.done():
        raise HTTPException(status_code=409, detail="Simulation is not running")
    sim.task.cancel()
    sim.task = None
    return {"running": False}


@router.get("/status")
def simulation_status(request: Request):
    sim = request.app.state.sim_state
    running = sim.task is not None and not sim.task.done()
    return {"running": running, "messages_generated": sim.generated}
