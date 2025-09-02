
import os, httpx
from fastapi import HTTPException
from dotenv import load_dotenv
load_dotenv()

VPIC_BASE = os.getenv("VPIC_BASE", "https://vpic.nhtsa.dot.gov/api")

async def decode_vin(vin: str):
    url = f"{VPIC_BASE}/vehicles/decodevinvalues/{vin}?format=json"
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(url)
    if r.status_code != 200:
        raise HTTPException(502, "vPIC call failed")
    data = r.json()["Results"][0]
    model_year = data.get("ModelYear")
    return {
        "make": data.get("Make") or None,
        "model": data.get("Model") or None,
        "model_year": int(model_year) if model_year and model_year.isdigit() else None,
        "fuel": data.get("FuelTypePrimary") or None,
        "engine": data.get("EngineModel") or data.get("EngineConfiguration") or None
    }
