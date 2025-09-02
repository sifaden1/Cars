
from fastapi import FastAPI
from .routers import vehicles

app = FastAPI(title="Auto Import Profit System (Pro)")
app.include_router(vehicles.router)

@app.get("/")
def root():
    return {"status":"ok","message":"Auto Import Profit System (Pro). Visit /docs for API."}
