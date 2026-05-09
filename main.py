from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import database

app = FastAPI(title="Weekly Meal Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

database.init_db()


# ── Schemas ───────────────────────────────────────────────
class MealPayload(BaseModel):
    week_key: str       # e.g. "2026-05-04"  (Monday of that week)
    day_index: int      # 0=Mon … 6=Sun
    meal_type: str      # "Breakfast" | "Lunch" | "Dinner"
    name: str


# ── Frontend ──────────────────────────────────────────────
@app.get("/")
def serve_index():
    return FileResponse("index.html")


# ── API ───────────────────────────────────────────────────
@app.get("/meals/{week_key}")
def get_meals(week_key: str):
    return database.get_week_meals(week_key)


@app.post("/meals", status_code=201)
def add_or_update_meal(payload: MealPayload):
    if not payload.name.strip():
        raise HTTPException(status_code=400, detail="Meal name cannot be empty")
    if payload.day_index not in range(7):
        raise HTTPException(status_code=400, detail="day_index must be 0–6")
    if payload.meal_type not in ("Breakfast", "Lunch", "Dinner"):
        raise HTTPException(status_code=400, detail="meal_type must be Breakfast, Lunch, or Dinner")
    return database.upsert_meal(
        payload.week_key,
        payload.day_index,
        payload.meal_type,
        payload.name.strip()
    )


@app.patch("/meals/{meal_id}/toggle")
def toggle_meal(meal_id: int):
    meal = database.toggle_cooked(meal_id)
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    return meal


@app.delete("/meals/{meal_id}", status_code=204)
def delete_meal(meal_id: int):
    if not database.delete_meal(meal_id):
        raise HTTPException(status_code=404, detail="Meal not found")