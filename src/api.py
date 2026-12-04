"""
SproutQ Food Redistribution Platform API — v3.0

Changes in p0-offer-workflow branch
------------------------------------
- SQLite-backed donation, offer and reservation workflow (src/db.py)
- Category-compatibility guard on NGO matching (server-side enforcement)
- Removed hardcoded impact-metric offsets (2140 kg / 42 partners)
- Benchmark rows without saved evidence marked is_real_empirical=False
- Weather fallback: existing diurnal model; source_label propagated (no change needed)
- Demo roles are explicitly labelled as demo-only in API responses

NOTE: Authentication uses fixed demo tokens. This is a research prototype.
Do not deploy to production without replacing auth and adding TLS.
"""

import sys
import os
import time
import uuid
import asyncio
import random
import json
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, List, Dict, Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Make sure sibling modules are importable
# ---------------------------------------------------------------------------
_src_dir = os.path.dirname(os.path.abspath(__file__))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

import generate_data
import classical_solver
import quantum_solver
import weather_service
import db as _db

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="SproutQ Food Redistribution Platform API",
    description=(
        "Research prototype for weather-aware food redistribution using LP, binary, and QAOA solvers. "
        "Pune-priority NGO network. Persistent offer/reservation workflow via SQLite. "
        "Authentication uses demo tokens — not for production deployment."
    ),
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5174",
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# In-memory stores (solver instances and weather; offers/donations → SQLite)
# ---------------------------------------------------------------------------
_instances: dict = {}
_consumer_donations: list = []
_consumer_requests: list = []
_needy_requests: list = []
_supplier_donations: list = []
_active_weather_override: Optional[dict] = None

# Thread-pool for blocking Qiskit & PuLP solver calls
_executor = ThreadPoolExecutor(max_workers=4)

# Qubit cap for QAOA / brute-force endpoints
QUBIT_LIMIT = 20

# ---------------------------------------------------------------------------
# SQLite persistence — initialise on startup
# ---------------------------------------------------------------------------
_db.init_db()
# Seed NGO capacity rows (INSERT OR IGNORE — safe to call repeatedly)
_db.seed_ngo_capacity(generate_data.get_all_pune_ngos())

# ---------------------------------------------------------------------------
# Pre-seeded Demo Users (Admin vs Needy User)
# ---------------------------------------------------------------------------
DEMO_USERS = {
    "admin": {
        "id": "USR-ADM-01",
        "username": "admin@sproutq.org",
        "name": "Pune Food Relief Operations Desk",
        "role": "admin",
        "organization": "SproutQ Logistics & Pune NGO Council",
        "locality": "Shivajinagar, Pune",
        "phone": "+91 20 2553 0100",
        "badge": "Admin / NGO & Supplier Operations",
    },
    "user": {
        "id": "USR-NEED-01",
        "username": "relief@punecommunity.org",
        "name": "Kothrud Community Relief & Food Aid",
        "role": "user",
        "organization": "Citizen / Needy Beneficiary Desk",
        "locality": "Kothrud, Pune",
        "phone": "+91 98220 44551",
        "badge": "Needy Requester / Beneficiary",
    },
}

# ---------------------------------------------------------------------------
# Request / Response Models
# ---------------------------------------------------------------------------
class LoginRequest(BaseModel):
    role: str = Field("admin", description="'admin' (NGOs & Suppliers) or 'user' (Needy Beneficiary)")
    username: Optional[str] = Field(None, description="Email or username")
    password: Optional[str] = Field(None, description="Password (optional for quick-demo)")


class GenerateRequest(BaseModel):
    n_sources: int = Field(4, ge=1, le=25, description="Number of food sources")
    n_ngos: int = Field(4, ge=1, le=25, description="Number of NGOs")
    city: Optional[str] = Field("pune", description="City key (default: Pune)")
    city_lat: Optional[float] = Field(None, description="Custom city latitude")
    city_lon: Optional[float] = Field(None, description="Custom city longitude")
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")


class InstanceIdRequest(BaseModel):
    instance_id: str
    weather: Optional[Dict[str, Any]] = None


class QuantumSolveRequest(BaseModel):
    maxiter: int = Field(100, ge=5, le=100)
    instance_id: str
    reps: int = Field(2, ge=1, le=10, description="QAOA circuit repetitions (p)")
    weather: Optional[Dict[str, Any]] = None


class WeatherSimulateRequest(BaseModel):
    preset: Optional[str] = Field(None, description="'normal' | 'heatwave' | 'monsoon' | 'humid_warm' | 'winter_morning'")
    temperature_c: Optional[float] = Field(None, ge=-10.0, le=60.0)
    humidity_pct: Optional[float] = Field(None, ge=5.0, le=100.0)
    rainfall_mm: Optional[float] = Field(None, ge=0.0, le=200.0)
    wind_speed_kmh: Optional[float] = Field(None, ge=0.0, le=150.0)
    condition: Optional[str] = Field(None)


class InstanceWeatherImpactRequest(BaseModel):
    instance_id: Optional[str] = Field(None, description="Instance ID to evaluate")
    instance: Optional[Dict[str, Any]] = Field(None, description="Direct instance payload")
    weather: Optional[Dict[str, Any]] = Field(None, description="Custom weather to evaluate under")



class NeedyMealRequest(BaseModel):
    instance_id: Optional[str] = Field(None, description="Active redistribution instance to attach to")
    requester_name: str = Field(..., description="Name of requester or community representative")
    category: str = Field("cooked_meals", description="cooked_meals | produce | bakery | dairy | canned_goods")
    servings_or_kg: float = Field(..., ge=1.0, le=500.0, description="Requested food quantity in kg")
    urgency: int = Field(3, ge=1, le=3, description="1 (Normal) to 3 (Immediate / Emergency)")
    locality: str = Field("Kothrud", description="Neighborhood in Pune / City")
    lat: Optional[float] = Field(None, description="Latitude of needy requester")
    lon: Optional[float] = Field(None, description="Longitude of needy requester")
    contact_phone: Optional[str] = Field(None, description="Contact phone for delivery coordination")
    notes: Optional[str] = Field(None, description="Special dietary or delivery notes")


class ConsumerDonationRequest(BaseModel):
    instance_id: Optional[str] = None
    donor_name: str = Field(..., description="Name of restaurant, market or donor")
    category: str = Field("produce", description="produce | dairy | bakery | cooked_meals | canned_goods")
    quantity_kg: float = Field(..., ge=1.0, le=1000.0, description="Quantity of surplus in kg")
    expiry_hours: float = Field(12.0, ge=1.0, le=120.0, description="Hours until food spoils")
    locality: Optional[str] = Field("Shivajinagar", description="Neighborhood or area")
    lat: Optional[float] = None
    lon: Optional[float] = None
    contact_phone: Optional[str] = Field(None, description="Contact number for pickup")
    notes: Optional[str] = Field(None, description="Special pickup or handling instructions")


class SupplierDonationRequest(BaseModel):
    supplier_name: str = Field(..., description="Name of wedding banquet, restaurant, caterer, corporate cafeteria, or individual")
    supplier_type: str = Field("wedding", description="'wedding' | 'restaurant' | 'corporate' | 'bakery' | 'supermarket' | 'individual'")
    category: str = Field("cooked_meals", description="'cooked_meals' | 'produce' | 'dairy' | 'bakery' | 'canned_goods'")
    dish_name: Optional[str] = Field("Surplus Cooked Meals & Dishes", description="Names or descriptions of food items")
    quantity_kg: float = Field(..., ge=1.0, le=5000.0, description="Surplus food quantity in kg")
    servings_count: Optional[int] = Field(None, ge=1, description="Estimated number of meal portions/servings")
    packaging_type: Optional[str] = Field("Standard Food Containers", description="Containers, handis, boxes, crates, insulated tubs")
    estimated_value_inr: Optional[float] = Field(None, ge=0.0, description="Estimated commercial value in INR")
    cooked_hours_ago: Optional[float] = Field(1.5, ge=0.0, le=72.0, description="Hours elapsed since preparation/cooking")
    expiry_hours: Optional[float] = Field(6.0, ge=0.5, le=120.0, description="Safe delivery & consumption window in hours")
    locality: str = Field("Kothrud", description="Pune locality or neighborhood")
    address: Optional[str] = Field(None, description="Detailed pickup address / landmark")
    lat: Optional[float] = Field(None, description="Pickup latitude")
    lon: Optional[float] = Field(None, description="Pickup longitude")
    contact_person: Optional[str] = Field(None, description="Name of host, chef, manager or coordinator")
    contact_phone: str = Field(..., description="Primary contact phone number for NGO coordination")
    pickup_instructions: Optional[str] = Field(None, description="Gate instructions, vehicle entry directions, or packaging notes")
    preferred_ngo_id: Optional[str] = Field(None, description="Optional target NGO ID to route directly")


class SupplierStatusUpdateRequest(BaseModel):
    status: str = Field(..., description="'pending_pickup' | 'ngo_dispatched' | 'received_at_hub' | 'distributed' | 'cancelled'")
    notes: Optional[str] = Field(None, description="Status update or dispatch log notes")


# ---------------------------------------------------------------------------
# New offer-workflow request models
# ---------------------------------------------------------------------------
class OfferRespondRequest(BaseModel):
    notes: Optional[str] = Field(None, description="Optional reason for rejection")


# ---------------------------------------------------------------------------
# Supplier & NGO Proximity Helper
# ---------------------------------------------------------------------------
def match_nearest_ngos_for_supplier(
    lat: float,
    lon: float,
    category: str,
    quantity_kg: float = 0.0,
    top_n: int = 3,
) -> List[Dict[str, Any]]:
    """
    Rank verified Pune NGOs by proximity for a given donor.

    Enforcement rules (server-side, not just informational):
    1. Category compatibility is mandatory — only NGOs that accept the food category
       are included in the returned list.
    2. remaining_capacity_kg is derived from the live SQLite ngo_capacity table
       (physical_capacity_kg - reserved_kg), not the static generate_data constant.
    3. If quantity_kg > 0, NGOs with remaining_capacity_kg < quantity_kg are
       included but flagged has_capacity=False so callers can filter.
    """
    # Expire stale offers before computing remaining capacity
    _db.expire_stale_offers()
    capacities = {c["ngo_id"]: c for c in _db.get_all_ngo_capacities()}

    pune_ngos = generate_data.get_all_pune_ngos()
    candidates = []
    for ngo in pune_ngos:
        # --- CORRECTNESS FIX: mandatory category gate ---
        if category not in ngo.get("accepted_categories", []):
            continue  # skip incompatible NGOs entirely

        cap_row = capacities.get(ngo["id"])
        remaining = cap_row["remaining_kg"] if cap_row else ngo.get("storage_capacity_kg", 0.0)
        physical = cap_row["physical_capacity_kg"] if cap_row else ngo.get("storage_capacity_kg", 0.0)

        dist = classical_solver.haversine_km(lat, lon, ngo["lat"], ngo["lon"])
        candidates.append({
            "id": ngo["id"],
            "name": ngo["name"],
            "locality": ngo["locality"],
            "address": ngo.get("address", f"{ngo['locality']}, Pune"),
            "lat": ngo["lat"],
            "lon": ngo["lon"],
            "distance_km": round(dist, 2),
            "contact": ngo.get("contact", "NGO Operations Desk"),
            "demand_kg": ngo.get("demand_kg", 100),
            "physical_capacity_kg": round(physical, 1),
            "remaining_capacity_kg": round(remaining, 1),
            "has_capacity": remaining >= quantity_kg if quantity_kg > 0 else True,
            "beneficiaries": ngo.get("beneficiaries", 200),
            "accepted_categories": ngo.get("accepted_categories", []),
            "category_compatible": True,  # all returned NGOs are compatible
            "eta_minutes": max(8, int(dist * 3.2)),
        })

    # Sort: eligible (has_capacity) first, then by ascending distance
    candidates.sort(key=lambda x: (not x["has_capacity"], x["distance_km"]))
    return candidates[:top_n]


def _init_supplier_donations() -> List[Dict[str, Any]]:
    """Initialize rich seed supplier donations across Pune."""
    donations = []
    pune_sources = generate_data.PUNE_VERIFIED_SOURCES
    for idx, s in enumerate(pune_sources):
        matched = match_nearest_ngos_for_supplier(s["lat"], s["lon"], s["category"], top_n=3)
        assigned = matched[0] if matched else None
        
        qty = s.get("quantity_kg", 100.0)
        servings = s.get("servings_count") or int(qty * 2.0)
        val = s.get("food_value_inr") or int(servings * 75)
        
        statuses = ["pending_pickup", "ngo_dispatched", "received_at_hub", "pending_pickup"]
        status = statuses[idx % len(statuses)]
        
        donations.append({
            "id": f"SUP-DON-{idx+1:03d}",
            "supplier_id": s["id"],
            "supplier_name": s["name"],
            "supplier_type": s.get("supplier_type", "restaurant"),
            "category": s["category"],
            "dish_name": s.get("dish_name", f"{s['category'].replace('_', ' ').title()} Surplus"),
            "quantity_kg": qty,
            "servings_count": servings,
            "food_value_inr": val,
            "co2_saved_kg": round(qty * 2.5, 1),
            "expiry_hours": s.get("expiry_hours", 8.0),
            "cooked_hours_ago": 1.5,
            "packaging_type": s.get("packaging_type", "Insulated Food Containers"),
            "locality": s["locality"],
            "address": s.get("address", f"{s['locality']}, Pune"),
            "lat": s["lat"],
            "lon": s["lon"],
            "contact_person": s.get("contact_person", "Duty Manager"),
            "contact_phone": s.get("contact_phone", "+91 20 2553 0100"),
            "pickup_instructions": "Loading dock accessible via main gate. Bring food crates.",
            "status": status,
            "assigned_ngo": assigned,
            "matched_ngos": matched,
            "timestamp": "Active Listing",
        })
    return donations


_supplier_donations = _init_supplier_donations()



# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _get_instance(instance_id: str) -> dict:
    """Retrieve instance or raise 404."""
    if instance_id not in _instances:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Instance '{instance_id}' not found. "
                "Generate one first via POST /instance/generate or GET /instance/pune-full."
            ),
        )
    return _instances[instance_id]


def _get_effective_weather(custom_weather: Optional[dict] = None) -> dict:
    """Returns active simulated weather or live weather feed."""
    if custom_weather:
        return custom_weather
    if _active_weather_override:
        return _active_weather_override
    return weather_service.fetch_live_weather("pune", 18.5204, 73.8567)


def _estimate_qubits(instance: dict) -> int:
    """Count binary variables for category-filtered source x NGO pairs."""
    from itertools import product as iproduct
    sources = instance["sources"]
    ngos = instance["ngos"]
    count = 0
    for s, n in iproduct(sources, ngos):
        if s["category"] in n["accepted_categories"]:
            count += 1
    return count


def _check_qubit_limit(instance: dict) -> int:
    """Raise HTTP 400 if instance exceeds QUBIT_LIMIT for QAOA simulation."""
    n_qubits = _estimate_qubits(instance)
    if n_qubits > QUBIT_LIMIT:
        raise HTTPException(
            status_code=400,
            detail=(
                f"This instance would require ~{n_qubits} qubits "
                f"(limit is {QUBIT_LIMIT} for QAOA simulation). "
                "Please generate a smaller instance - try n_sources <= 4 and n_ngos <= 4."
            ),
        )
    return n_qubits


# ---------------------------------------------------------------------------
# Authentication Endpoints
# ---------------------------------------------------------------------------
@app.post("/auth/login", tags=["Auth"])
async def login(req: LoginRequest):
    """
    Authenticate as Admin (NGO Owners & Food Suppliers) or User (Needy Beneficiary).
    Supports 1-click quick-demo credentials or custom user profiles.
    """
    role = req.role.lower().strip()
    if role not in ["admin", "user"]:
        role = "admin"

    profile = DEMO_USERS.get(role, DEMO_USERS["admin"]).copy()
    if req.username:
        profile["username"] = req.username
        if role == "admin" and not req.username.startswith("admin"):
            profile["name"] = req.username.split("@")[0].title() + " (Supplier/NGO Admin)"
        elif role == "user" and not req.username.startswith("relief"):
            profile["name"] = req.username.split("@")[0].title() + " (Food Aid Requester)"

    token = f"tok_{role}_{uuid.uuid4().hex[:12]}"
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": profile,
    }


@app.get("/auth/me", tags=["Auth"])
async def get_me(role: str = Query("admin")):
    """Get profile info for active role."""
    r = role.lower().strip()
    return DEMO_USERS.get(r, DEMO_USERS["admin"])


# ---------------------------------------------------------------------------
# Weather Planning & Spoilage Analysis Endpoints
# ---------------------------------------------------------------------------
@app.get("/weather/current", tags=["Weather"])
async def get_current_weather(
    city: str = Query("pune"),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None)
):
    """
    Returns real-time or active simulated weather with spoilage acceleration factors
    and transit friction index for redistribution optimization.
    """
    if _active_weather_override:
        return {
            "is_override": True,
            **_active_weather_override,
        }

    weather_data = weather_service.fetch_live_weather(city=city, lat=lat, lon=lon)
    return {
        "is_override": False,
        **weather_data,
    }


@app.get("/weather/analysis", tags=["Weather"])
async def get_weather_analysis(
    city: str = Query("pune"),
    lat: Optional[float] = Query(None),
    lon: Optional[float] = Query(None)
):
    """
    Deep Weather-Based Spoilage & Logistics Analysis for Pune food redistribution:
    - Real-time OpenWeatherMap observations
    - Per-food-category decay multiplier and safe delivery countdowns (hours & minutes)
    - Monsoon road transit friction and waterlogging delay %
    - Pune micro-zone logistics vulnerability rankings (Shivajinagar, Hinjawadi, Hadapsar, Kothrud, Viman Nagar, Swargate)
    - Fleet & cold-chain insulation dispatch rules
    - Quantum QAOA & Classical ILP solver weight adaptations
    """
    if _active_weather_override:
        return {
            "is_override": True,
            **_active_weather_override,
        }

    weather_data = weather_service.fetch_live_weather(city=city, lat=lat, lon=lon)
    return {
        "is_override": False,
        **weather_data,
    }


@app.post("/weather/simulate", tags=["Weather"])
async def simulate_weather(req: WeatherSimulateRequest):
    """
    Allows Admin or User to simulate different weather scenarios
    (e.g., Summer Heatwave 38.5°C, Heavy Monsoon Downpour, Humid Warm, Pleasant Spring)
    and see how the Quantum & Classical solvers dynamically adapt.
    """
    global _active_weather_override

    if req.preset and req.preset in weather_service.WEATHER_PRESETS:
        p = weather_service.WEATHER_PRESETS[req.preset]
        wind = p.get("wind", 10.0)
        press = p.get("pressure", 1012.0)
        impact = weather_service.calculate_weather_impact(
            temp_c=p["temp"],
            humidity_pct=p["humidity"],
            rainfall_mm=p["rain"],
            condition=p["condition"],
            wind_speed_kmh=wind,
            pressure_hpa=press
        )
        impact["preset"] = req.preset
        impact["preset_name"] = p["name"]
        impact["source"] = "simulated_preset"
        impact["source_label"] = f"Simulation: {p['name']}"
        impact["city"] = "Pune (Simulated)"
        impact["lat"] = weather_service.PUNE_LAT
        impact["lon"] = weather_service.PUNE_LON
        impact["feels_like_c"] = round(p["temp"] + 1.2, 1)
        impact["cloudiness_pct"] = 85 if p["rain"] > 0 else 15
        impact["visibility_km"] = 4.0 if p["rain"] > 15 else 10.0
        impact["weather_icon"] = "10d" if p["rain"] > 0 else ("01d" if p["temp"] > 30 else "02d")
        impact["fetched_at"] = time.strftime("%Y-%m-%d %H:%M:%S IST")
        _active_weather_override = impact
        return {
            "message": f"Weather preset '{p['name']}' activated successfully.",
            "weather": impact,
        }

    if req.temperature_c is not None:
        humidity = req.humidity_pct if req.humidity_pct is not None else 50.0
        rain = req.rainfall_mm if req.rainfall_mm is not None else 0.0
        wind = req.wind_speed_kmh if req.wind_speed_kmh is not None else 10.0
        cond = req.condition or (
            "Custom Heatwave" if req.temperature_c >= 35 else (
                "Custom Monsoon" if rain >= 10 else "Custom Conditions"
            )
        )
        impact = weather_service.calculate_weather_impact(
            temp_c=req.temperature_c,
            humidity_pct=humidity,
            rainfall_mm=rain,
            condition=cond,
            wind_speed_kmh=wind,
        )
        impact["preset"] = "custom"
        impact["preset_name"] = f"Custom ({req.temperature_c}°C, {rain}mm rain)"
        impact["source"] = "simulated_custom"
        impact["source_label"] = f"Custom Simulation ({req.temperature_c}°C, {rain}mm)"
        impact["city"] = "Pune (Custom)"
        impact["lat"] = weather_service.PUNE_LAT
        impact["lon"] = weather_service.PUNE_LON
        impact["feels_like_c"] = round(req.temperature_c + (humidity - 50) * 0.05, 1)
        impact["cloudiness_pct"] = 80 if rain > 0 else 20
        impact["visibility_km"] = 5.0 if rain > 10 else 10.0
        impact["weather_icon"] = "10d" if rain > 0 else ("01d" if req.temperature_c > 30 else "02d")
        impact["fetched_at"] = time.strftime("%Y-%m-%d %H:%M:%S IST")
        _active_weather_override = impact
        return {
            "message": "Custom weather conditions set.",
            "weather": impact,
        }

    # Reset override to live feed
    _active_weather_override = None
    live = weather_service.fetch_live_weather("pune")
    return {
        "message": "Weather simulation reset to live feed.",
        "weather": live,
    }


@app.get("/weather/presets", tags=["Weather"])
async def get_weather_presets():
    """Returns available weather simulation presets."""
    return {"presets": weather_service.WEATHER_PRESETS}


@app.get("/weather/forecast", tags=["Weather"])
async def get_weather_forecast(city: str = Query("pune"), hours: int = Query(12, ge=4, le=24)):
    """
    Returns 12-hour diurnal solar & humidity forecast for Pune with hourly
    spoilage decay multipliers and optimal dispatch window recommendations.
    """
    forecast = weather_service.get_weather_forecast_hourly(city=city, hours=hours)
    return {
        "city": city.title(),
        "hours_projected": len(forecast),
        "forecast": forecast,
    }


@app.post("/weather/instance-impact", tags=["Weather"])
async def get_instance_weather_impact(req: InstanceWeatherImpactRequest):
    """
    Calculates per-source batch accelerated spoilage, safe delivery countdowns,
    and cold-chain fleet requirements for an active redistribution scenario.
    """
    target_inst = None
    if req.instance:
        target_inst = req.instance
    elif req.instance_id:
        target_inst = _get_instance(req.instance_id)
    else:
        # Fallback to full Pune scenario or empty instance
        all_sources = generate_data.get_all_pune_sources()
        target_inst = {"city": "pune", "sources": all_sources}

    weather = _get_effective_weather(req.weather)
    result = weather_service.calculate_instance_weather_impact(target_inst, weather)
    return result



# ---------------------------------------------------------------------------
# City & Pune Verified NGOs Network Catalog
# ---------------------------------------------------------------------------
@app.get("/cities", tags=["Meta"])
async def get_cities():
    """Returns catalog of supported Indian metropolitan cities with Pune at #1 priority."""
    cities_list = []
    # Ensure Pune is always first in the returned catalog
    ordered_keys = ["pune"] + [k for k in generate_data.INDIAN_METRO_CITIES.keys() if k != "pune"]

    for key in ordered_keys:
        data = generate_data.INDIAN_METRO_CITIES[key]
        cities_list.append({
            "key": key,
            "name": data["name"],
            "state": data["state"],
            "lat": data["center"][0],
            "lon": data["center"][1],
            "spread": data.get("spread", 0.07),
            "localities": data.get("localities", []),
            "is_priority": key == "pune",
        })
    return {"cities": cities_list, "priority_city": "pune"}


@app.get("/cities/pune/all-ngos", tags=["Pune"])
async def get_all_pune_ngos():
    """
    Returns ALL 16 verified Pune Food NGOs with complete GPS locations,
    accepted food categories, demand kg, storage capacity, and direct contacts.
    """
    ngos = generate_data.get_all_pune_ngos()
    return {
        "city": "Pune",
        "state": "Maharashtra",
        "center": [18.5204, 73.8567],
        "count": len(ngos),
        "ngos": ngos,
    }


@app.get("/cities/pune/all-sources", tags=["Pune"])
async def get_all_pune_sources():
    """Returns all 12 verified Pune Food Sources / Donors with GPS locations."""
    sources = generate_data.get_all_pune_sources()
    return {
        "city": "Pune",
        "state": "Maharashtra",
        "center": [18.5204, 73.8567],
        "count": len(sources),
        "sources": sources,
    }


# ---------------------------------------------------------------------------
# Instance Generation & Full Network Scenario
# ---------------------------------------------------------------------------
@app.get("/instance/pune-full", tags=["Pune"])
async def get_pune_full_scenario():
    """
    Generate and store a full city-scale Pune redistribution scenario mapping
    all 16 verified Pune Food NGOs and 12 Food Sources with active weather context.
    """
    all_ngos = generate_data.get_all_pune_ngos()
    all_sources = generate_data.get_all_pune_sources()
    weather = _get_effective_weather()

    payload = {
        "city": "Pune",
        "city_key": "pune",
        "city_center": [18.5204, 73.8567],
        "sources": all_sources,
        "ngos": all_ngos,
        "vehicles": [
            {"id": "V1", "capacity_kg": 250, "cost_per_km": 0.4},
            {"id": "V2", "capacity_kg": 200, "cost_per_km": 0.4},
            {"id": "V3", "capacity_kg": 150, "cost_per_km": 0.4},
            {"id": "V4", "capacity_kg": 150, "cost_per_km": 0.4},
            {"id": "V5", "capacity_kg": 100, "cost_per_km": 0.4},
        ],
        "weather": weather,
        "needy_user_requests": _needy_requests,
    }

    instance_id = "pune-full-network"
    _instances[instance_id] = payload

    return {
        "instance_id": instance_id,
        "n_sources": len(all_sources),
        "n_ngos": len(all_ngos),
        **payload,
    }


@app.post("/instance/generate", tags=["Instance"])
async def generate_instance(req: GenerateRequest):
    """
    Generate a food-redistribution instance located in a chosen Indian city (default: Pune).
    """
    if req.seed is not None:
        random.seed(req.seed)

    city_center = None
    if req.city_lat is not None and req.city_lon is not None:
        city_center = (req.city_lat, req.city_lon)

    try:
        payload = generate_data.generate(
            n_sources=req.n_sources,
            n_ngos=req.n_ngos,
            city=req.city or "pune",
            city_center=city_center,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Instance generation failed: {exc}",
        )

    # Attach weather context and live needy requests
    payload["weather"] = _get_effective_weather()
    payload["needy_user_requests"] = [
        r for r in _needy_requests
        if r.get("city_key", "pune") == req.city or req.city == "pune"
    ]

    instance_id = str(uuid.uuid4())
    _instances[instance_id] = payload

    return {
        "instance_id": instance_id,
        "n_sources": req.n_sources,
        "n_ngos": req.n_ngos,
        **payload,
    }


@app.get("/instance/{instance_id}", tags=["Instance"])
async def get_instance(instance_id: str):
    """Return a previously generated instance by its ID."""
    inst = _get_instance(instance_id)
    inst["weather"] = _get_effective_weather()
    inst["needy_user_requests"] = _needy_requests
    return inst


# ---------------------------------------------------------------------------
# Solvers with Weather-Aware Optimization
# ---------------------------------------------------------------------------
def _run_classical_solver(instance: dict, weather: dict, model_type: str = "continuous") -> dict:
    if model_type == "binary_capacity":
        return classical_solver.solve_binary_capacity_constrained(instance, weather=weather)
    elif model_type == "binary_baseline":
        return classical_solver.solve_binary_separable_exact(instance, weather=weather)
    elif model_type == "continuous":
        return classical_solver.solve(instance, weather=weather)
    raise ValueError("Unknown classical model")


def _run_quantum_solver(instance: dict, reps: int, weather: dict, maxiter: int = 100) -> dict:
    import numpy as np
    base = dict(objective_value=None, allocation_utility=None, penalized_objective=None,
                runtime_sec=None, assignments=[], is_qaoa=False, error=None,
                model_type="binary_baseline", execution="classical_statevector_simulator")
    try:
        qp, names = quantum_solver.build_qubo(instance, weather=weather)
    except (ValueError, TypeError, KeyError):
        return dict(base, status="INVALID_INPUT", error="Invalid input or no eligible unexpired pairs.")
    base["n_qubits"] = qp.get_num_binary_vars()
    if not quantum_solver._QISKIT_AVAILABLE:
        return dict(base, status="UNAVAILABLE_NO_QISKIT", error="Qiskit dependencies unavailable in the API environment.")
    try:
        result, runtime = quantum_solver.solve_qaoa(qp, reps=reps, maxiter=maxiter)
        order = getattr(result, "variable_names", None) or [v.name for v in qp.variables]
        indicators = dict(zip(order, result.x))
        report = classical_solver.validator.validate_allocation(instance, indicators, model_type="binary_baseline")
        status = getattr(result.status, "name", str(result.status))
        if status not in ("SUCCESS", "OPTIMAL", "Optimal"):
            return dict(base, status="SOLVER_FAILED", error="Quantum optimizer did not return success.")
        if not report["is_valid"] or len(result.x) != len(qp.variables):
            return dict(base, status="INFEASIBLE_RESULT", validation=report, error="Quantum assignment failed validation.")
        weights = classical_solver.calculate_edge_weights(instance, weather=weather)["linear_rewards"]
        sources = {v["id"]: v for v in instance["sources"]}
        assignments = [dict(source=i, ngo=j, kg=sources[i]["quantity_kg"]) for (i,j), name in names.items() if indicators.get(name, 0) > .5]
        utility = sum(weights[(v["source"], v["ngo"])] for v in assignments)
        bits = np.array([indicators[v.name] for v in qp.variables])
        penalized = float(bits @ qp.objective.linear.to_array() + bits @ qp.objective.quadratic.to_array() @ bits + qp.objective.constant)
        return dict(base, status="SUCCESS", is_qaoa=True, objective_value=utility,
                    allocation_utility=utility, penalized_objective=penalized,
                    solver_reported_objective=float(result.fval), runtime_sec=runtime,
                    assignments=assignments, total_shipped_kg=sum(v["kg"] for v in assignments), validation=report)
    except RuntimeError:
        return dict(base, status="SOLVER_FAILED", error="Quantum solver execution failed.")
    except Exception:
        return dict(base, status="EXECUTION_ERROR", error="Unexpected quantum execution error.")


def _run_comparison(instance: dict, weather: dict) -> dict:
    # 1. Classical Continuous LP
    classical = classical_solver.solve(instance, weather=weather)

    # 2. Capacity-Constrained Exact Binary Solver
    cap_binary = classical_solver.solve_binary_capacity_constrained(instance, weather=weather)

    # 3. Vectorized exact binary ground truth (Baseline separable QUBO)
    qp, var_names = quantum_solver.build_qubo(instance, weather=weather)
    n_qubits = qp.get_num_binary_vars()
    exact = quantum_solver.solve_exact_binary(qp)

    qaoa = _run_quantum_solver(instance, reps=2, weather=weather)
    qaoa_obj = qaoa["objective_value"]
    qaoa_runtime = qaoa["runtime_sec"]
    optimality_gap_pct = None
    if qaoa_obj is not None and exact["objective_value"]:
        optimality_gap_pct = 100 * (exact["objective_value"] - qaoa_obj) / abs(exact["objective_value"])

    return {
        "n_qubits": n_qubits,
        "weather": weather,
        "classical_ilp": {
            "status": classical["status"],
            "objective_value": classical["objective_value"],
            "runtime_sec": classical["runtime_sec"],
            "assignments": classical["assignments"],
            "demand_satisfaction_pct": classical["demand_satisfaction_pct"],
            "supply_utilization_pct": classical["supply_utilization_pct"],
            "total_shipped_kg": classical["total_shipped_kg"],
            "validation": classical.get("validation"),
        },
        "capacity_constrained_binary": {
            "status": cap_binary["status"],
            "objective_value": cap_binary["objective_value"],
            "runtime_sec": cap_binary["runtime_sec"],
            "assignments": cap_binary["assignments"],
            "total_shipped_kg": cap_binary["total_shipped_kg"],
            "validation": cap_binary.get("validation"),
        },
        "exact_binary": {
            "objective_value": exact["objective_value"],
            "runtime_sec": exact["runtime_sec"],
            "assignment": exact["assignment"],
            "model": "baseline_separable_qubo",
        },
        "qaoa": qaoa,
        "comparison": {
            "exact_optimum": exact["objective_value"],
            "capacity_constrained_optimum": cap_binary["objective_value"],
            "qaoa_result": round(qaoa_obj, 4) if qaoa_obj is not None else None,
            "optimality_gap_pct": optimality_gap_pct,
            "exact_runtime_sec": exact["runtime_sec"],
            "qaoa_runtime_sec": round(qaoa_runtime, 4) if qaoa_runtime is not None else None,
            "classical_ilp_runtime_sec": classical["runtime_sec"],
            "capacity_constrained_runtime_sec": cap_binary["runtime_sec"],
        },
    }


@app.post("/solve/classical", tags=["Solve"])
async def solve_classical(req: InstanceIdRequest, model: Literal["continuous", "binary_capacity", "binary_baseline"] = Query("continuous")):
    instance = _get_instance(req.instance_id)
    weather = _get_effective_weather(req.weather)

    try:
        result = await asyncio.to_thread(_run_classical_solver, instance, weather, model_type=model)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Classical solver failed: {exc}")

    return {
        "instance_id": req.instance_id,
        "solver": f"classical_{model}",
        "weather": weather,
        **result,
    }


@app.post("/solve/quantum", tags=["Solve"])
async def solve_quantum(req: QuantumSolveRequest):
    instance = _get_instance(req.instance_id)
    _check_qubit_limit(instance)
    weather = _get_effective_weather(req.weather)

    try:
        result = await asyncio.to_thread(_run_quantum_solver, instance, req.reps, weather, req.maxiter)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Quantum solver failed: {exc}")

    return {
        "instance_id": req.instance_id,
        "solver": "qaoa",
        "reps": req.reps,
        "weather": weather,
        **result,
    }


@app.post("/solve/compare", tags=["Solve"])
async def solve_compare(req: InstanceIdRequest):
    instance = _get_instance(req.instance_id)
    _check_qubit_limit(instance)
    weather = _get_effective_weather(req.weather)

    try:
        result = await asyncio.to_thread(_run_comparison, instance, weather)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {exc}")

    return {
        "instance_id": req.instance_id,
        **result,
    }


@app.get("/benchmarks", tags=["Solve"])
async def get_benchmarks():
    research_dir = os.path.join(_src_dir, "..", "research_revision", "results", "raw")
    stats_file = os.path.join(research_dir, "05d_audit_stats.json")
    qaoa_stats = None
    if os.path.exists(stats_file):
        try:
            with open(stats_file, "r", encoding="utf-8") as f:
                qaoa_stats = json.load(f)
        except Exception:
            pass

    benchmark_points = [
        {
            # Saved evidence: research_revision/results/raw/qaoa_20seeds_*.json
            # 20-seed QAOA campaign on 15-qubit separable QUBO, Qiskit 0.45.3 / Aer 0.13.3
            "label": "4x4 (15 qubits)",
            "qubits": 15,
            "classical_rt": 0.0042,
            "classical_obj": 11288.21,
            "exact_obj": 100.9746,
            "capacity_binary_obj": 99.6719,
            "qaoa_obj": 100.6495,
            "qaoa_rt": 154.35,  # median excluding anomalous run 11; full mean 927.81 s
            "qaoa_feasible_prob": 0.0817,
            "qaoa_opt_prob": 1.24e-5,
            "opt_hit_rate": "13/20 (65%)",
            "is_real_empirical": True,
            "evidence_file": "research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json",
        },
        {
            # No saved solver run exists for this size. Values are illustrative only.
            "label": "8x8 (32 pairs)",
            "qubits": 32,
            "classical_rt": None,
            "classical_obj": None,
            "exact_obj": None,
            "capacity_binary_obj": None,
            "qaoa_obj": None,
            "qaoa_rt": None,
            "is_real_empirical": False,
            "evidence_file": None,
            "note": "No saved solver run. Row shown for scale reference only.",
        },
        {
            # No saved solver run exists for this size. Values are illustrative only.
            "label": "16x16 (64 pairs)",
            "qubits": 64,
            "classical_rt": None,
            "classical_obj": None,
            "exact_obj": None,
            "capacity_binary_obj": None,
            "qaoa_obj": None,
            "qaoa_rt": None,
            "is_real_empirical": False,
            "evidence_file": None,
            "note": "No saved solver run. Row shown for scale reference only.",
        },
        {
            # No saved solver run exists for this size. Values are illustrative only.
            "label": "25x15 (scaled)",
            "qubits": 375,
            "classical_rt": None,
            "classical_obj": None,
            "exact_obj": None,
            "capacity_binary_obj": None,
            "qaoa_obj": None,
            "qaoa_rt": None,
            "is_real_empirical": False,
            "evidence_file": None,
            "note": "No saved solver run. Row shown for scale reference only.",
        },
    ]

    return {
        "benchmark_data": benchmark_points,
        "empirical_qaoa_campaign": qaoa_stats,
        "source": "SproutQ Research Evaluation Suite — sanket_2026/results/",
        "note": (
            "Only the 4x4 row has saved evidence files. "
            "Rows marked is_real_empirical=False have no corresponding saved solver outputs."
        ),
    }



# ---------------------------------------------------------------------------
# Needy User Portal & Live Request Pinned on Map
# ---------------------------------------------------------------------------
@app.post("/needy/request", tags=["Needy User"])
async def submit_needy_meal_request(req: NeedyMealRequest):
    """
    Submits a meal / food aid request from a needy individual, family or shelter.
    Pins their live GPS location on the map, finds the nearest verified Pune NGO,
    and updates the active redistribution instance.
    """
    req_id = f"NEED-{str(uuid.uuid4())[:8].upper()}"
    
    # Resolve coordinates (default to Pune locality coordinates)
    lat = req.lat
    lon = req.lon
    if lat is None or lon is None:
        # Locality coordinate lookup for Pune
        loc_coords = {
            "Shivajinagar": (18.5314, 73.8446),
            "Kothrud": (18.5074, 73.8077),
            "Swargate": (18.5018, 73.8585),
            "Hinjawadi": (18.5913, 73.7389),
            "Viman Nagar": (18.5679, 73.9143),
            "Hadapsar": (18.5089, 73.9260),
            "Katraj": (18.4575, 73.8565),
            "Aundh": (18.5590, 73.8040),
            "Baner": (18.5580, 73.7920),
            "PCMC": (18.6512, 73.7667),
            "Camp": (18.5112, 73.8791),
            "Kalyani Nagar": (18.5492, 73.9038),
            "Wagholi": (18.5806, 73.9782),
        }
        base = loc_coords.get(req.locality, (18.5204, 73.8567))
        lat, lon = generate_data.random_point_near(base[0], base[1], spread=0.012)

    # Find closest verified Pune NGO
    pune_ngos = generate_data.get_all_pune_ngos()
    closest_ngo = None
    min_dist = float("inf")
    for ngo in pune_ngos:
        d = classical_solver.haversine_km(lat, lon, ngo["lat"], ngo["lon"])
        if d < min_dist:
            min_dist = d
            closest_ngo = ngo

    record = {
        "id": req_id,
        "requester_name": req.requester_name,
        "category": req.category,
        "servings_or_kg": round(req.servings_or_kg, 1),
        "urgency": req.urgency,
        "locality": req.locality,
        "lat": round(lat, 5),
        "lon": round(lon, 5),
        "contact_phone": req.contact_phone or "Community Volunteer Desk",
        "notes": req.notes or "Urgent community food aid",
        "status": "Allocated to Nearest NGO Hub",
        "closest_ngo": {
            "id": closest_ngo["id"] if closest_ngo else "NGO_PUN_01",
            "name": closest_ngo["name"] if closest_ngo else "Robin Hood Army Pune",
            "locality": closest_ngo["locality"] if closest_ngo else "Shivajinagar",
            "distance_km": round(min_dist, 2),
            "contact": closest_ngo["contact"] if closest_ngo else "Desk",
        },
        "city_key": "pune",
        "timestamp": "Just now",
    }

    _needy_requests.append(record)

    # If an instance is active, also add as a consumer request for solver consideration
    if req.instance_id and req.instance_id in _instances:
        inst = _instances[req.instance_id]
        if "needy_user_requests" not in inst:
            inst["needy_user_requests"] = []
        inst["needy_user_requests"].append(record)

    return {
        "message": "Meal assistance request registered successfully!",
        "request": record,
        "closest_ngo": record["closest_ngo"],
    }


@app.get("/needy/requests", tags=["Needy User"])
async def list_needy_requests():
    """Returns all needy food aid requests."""
    return {
        "count": len(_needy_requests),
        "requests": _needy_requests,
    }


@app.get("/needy/nearby-relief", tags=["Needy User"])
async def get_nearby_relief_centers(
    lat: float = Query(18.5204),
    lon: float = Query(73.8567),
    category: Optional[str] = Query(None)
):
    """
    Finds nearby verified Pune NGOs sorted by distance to user coordinates.
    """
    pune_ngos = generate_data.get_all_pune_ngos()
    results = []
    for ngo in pune_ngos:
        if category and category not in ngo["accepted_categories"]:
            continue
        dist = classical_solver.haversine_km(lat, lon, ngo["lat"], ngo["lon"])
        results.append({
            **ngo,
            "distance_km": round(dist, 2),
        })

    results.sort(key=lambda x: x["distance_km"])
    return {
        "user_location": [lat, lon],
        "count": len(results),
        "relief_centers": results[:8],
    }


# ---------------------------------------------------------------------------
# Consumer & Community Impact Endpoints
# ---------------------------------------------------------------------------
@app.post("/consumer/donate", tags=["Consumer"])
async def consumer_donate(req: ConsumerDonationRequest):
    """Allow restaurants, supermarkets, or individuals to post surplus food."""
    donation_id = f"DON-{str(uuid.uuid4())[:8].upper()}"
    source_id = f"S_USR_{len(_consumer_donations) + 1}"

    instance = _instances.get(req.instance_id) if req.instance_id else None
    city_center = instance.get("city_center", [18.5204, 73.8567]) if instance else [18.5204, 73.8567]

    lat = req.lat if req.lat is not None else generate_data.random_point_near(city_center[0], city_center[1], 0.05)[0]
    lon = req.lon if req.lon is not None else generate_data.random_point_near(city_center[0], city_center[1], 0.05)[1]

    new_source = {
        "id": source_id,
        "name": f"{req.donor_name} ({req.locality or 'Surplus Hub'})",
        "category": req.category,
        "quantity_kg": round(req.quantity_kg, 1),
        "expiry_hours": round(req.expiry_hours, 1),
        "lat": lat,
        "lon": lon,
        "locality": req.locality or "Shivajinagar",
        "pickup_ready": True,
    }

    if instance:
        instance["sources"].append(new_source)

    record = {
        "donation_id": donation_id,
        "source": new_source,
        "contact_phone": req.contact_phone or "Verified Supplier Desk",
        "notes": req.notes or "Packed in food-grade insulated containers",
        "status": "Listed (Ready for Quantum Dispatch)",
        "timestamp": "Just now",
    }
    _consumer_donations.append(record)

    return {
        "message": "Surplus food donation submitted successfully!",
        "donation": record,
        "instance_updated": instance is not None,
    }


@app.get("/consumer/stats", tags=["Consumer"])
async def consumer_stats():
    """
    Returns community impact statistics for this session only.
    No baseline offsets are added. A registered donation is not a completed delivery.
    Only actual session records (since server start or last DB init) are counted.
    """
    total_kg_donated = sum(d["source"]["quantity_kg"] for d in _consumer_donations)
    total_needy_served = sum(r["servings_or_kg"] for r in _needy_requests)

    # Count accepted (NGO-confirmed) offers from persistent store
    accepted_donations = _db.list_donations(status="accepted")
    accepted_kg = sum(float(d["quantity_kg"]) for d in accepted_donations)

    return {
        "session_donations_count": len(_consumer_donations),
        "session_kg_registered": round(total_kg_donated, 1),
        "needy_requests_count": len(_needy_requests),
        "needy_kg_requested": round(total_needy_served, 1),
        "accepted_donations_count": len(accepted_donations),
        "accepted_kg": round(accepted_kg, 1),
        # Note: accepted does not mean collected or delivered.
        # Delivery confirmation requires a separate pickup receipt step (not yet implemented).
        "note": (
            "Counts reflect registered records in this prototype session. "
            "No deliveries have been verified. No impact estimates are reported."
        ),
        "recent_needy_requests": _needy_requests[-8:],
        "recent_donations": _consumer_donations[-8:],
    }


# ---------------------------------------------------------------------------
# Food Supplier & Donor Network Endpoints (Weddings, Restaurants & Donors)
# ---------------------------------------------------------------------------
_LOC_COORDS = {
    "Shivajinagar": (18.5314, 73.8446),
    "Kothrud": (18.5074, 73.8077),
    "Swargate": (18.5018, 73.8585),
    "Hinjawadi": (18.5913, 73.7389),
    "Viman Nagar": (18.5679, 73.9143),
    "Hadapsar": (18.5089, 73.9260),
    "Katraj": (18.4575, 73.8565),
    "Aundh": (18.5590, 73.8040),
    "Baner": (18.5580, 73.7920),
    "PCMC": (18.6512, 73.7667),
    "Camp": (18.5112, 73.8791),
    "Kalyani Nagar": (18.5492, 73.9038),
    "Wagholi": (18.5806, 73.9782),
    "Wakad": (18.5980, 73.7620),
    "Karve Nagar": (18.4980, 73.8180),
}

_VAL_MULT = {
    "cooked_meals": 85.0,
    "dairy": 65.0,
    "produce": 40.0,
    "bakery": 60.0,
    "canned_goods": 90.0,
}


@app.post("/supplier/donate", tags=["Food Suppliers"])
async def supplier_donate(req: SupplierDonationRequest):
    """
    Registers surplus food donation and immediately attempts to create a
    pending offer to the nearest eligible NGO with available capacity.

    Workflow states returned in `donation.status`:
      listed   — no compatible NGO with capacity found
      offered  — pending offer sent to an NGO (see `active_offer`)
      accepted — NGO confirmed the offer
      cancelled — donor cancelled before acceptance

    Category compatibility is enforced server-side: only NGOs that accept
    the food category are considered. If no NGO has sufficient remaining
    capacity the donation is listed with `active_offer: null` and an
    explanatory message.
    """
    lat = req.lat
    lon = req.lon
    if lat is None or lon is None:
        base = _LOC_COORDS.get(req.locality, (18.5204, 73.8567))
        lat, lon = generate_data.random_point_near(base[0], base[1], spread=0.008)

    qty = round(req.quantity_kg, 1)
    servings = req.servings_count or int(qty * 2.0)
    estimated_val = req.estimated_value_inr or round(
        servings * _VAL_MULT.get(req.category, 75.0), 0
    )

    don_data = {
        "supplier_name": req.supplier_name,
        "supplier_type": req.supplier_type,
        "category": req.category,
        "dish_name": req.dish_name or f"{req.category.replace('_', ' ').title()} Surplus",
        "quantity_kg": qty,
        "expiry_hours": req.expiry_hours or 6.0,
        "locality": req.locality,
        "address": req.address or f"{req.locality}, Pune",
        "lat": round(lat, 5),
        "lon": round(lon, 5),
        "contact_person": req.contact_person or "Duty Manager / Host",
        "contact_phone": req.contact_phone,
        "pickup_instructions": (
            req.pickup_instructions or "Pickup via main gate. Staff available to assist with loading."
        ),
    }
    don_id = _db.create_donation(don_data)

    # Find compatible NGOs with capacity; exclude those that already rejected this donation
    matched_ngos = match_nearest_ngos_for_supplier(lat, lon, req.category, quantity_kg=qty, top_n=5)
    eligible = [n for n in matched_ngos if n["has_capacity"]]

    # Apply preferred NGO if requested
    if req.preferred_ngo_id:
        preferred = [n for n in eligible if n["id"] == req.preferred_ngo_id]
        if preferred:
            eligible = preferred + [n for n in eligible if n["id"] != req.preferred_ngo_id]

    active_offer = None
    offer_message = "No compatible NGO with sufficient remaining capacity found."
    if eligible:
        top = eligible[0]
        try:
            active_offer = _db.create_offer(
                donation_id=don_id,
                ngo_id=top["id"],
                ngo_name=top["name"],
                quantity_kg=qty,
            )
            offer_message = (
                f"Pending offer sent to {top['name']} ({top['distance_km']} km). "
                f"Offer expires in {_db.OFFER_TIMEOUT_SECONDS // 60} min "
                f"(demo assumption — set SPROUTQ_OFFER_TIMEOUT_SECONDS to adjust)."
            )
        except ValueError as e:
            offer_message = str(e)

    don = _db.get_donation(don_id)

    # Also keep legacy in-memory list for backward-compat with existing frontend tabs
    legacy_record = {
        "id": don_id,
        "supplier_name": req.supplier_name,
        "supplier_type": req.supplier_type,
        "category": req.category,
        "dish_name": don_data["dish_name"],
        "quantity_kg": qty,
        "servings_count": servings,
        "food_value_inr": estimated_val,
        "co2_saved_kg": round(qty * 2.5, 1),
        "expiry_hours": don_data["expiry_hours"],
        "locality": req.locality,
        "address": don_data["address"],
        "lat": don_data["lat"],
        "lon": don_data["lon"],
        "contact_person": don_data["contact_person"],
        "contact_phone": req.contact_phone,
        "pickup_instructions": don_data["pickup_instructions"],
        "status": don["status"] if don else "listed",
        "matched_ngos": matched_ngos[:3],
        "active_offer": active_offer,
    }
    _supplier_donations.insert(0, legacy_record)

    return {
        "message": offer_message,
        "donation_id": don_id,
        "donation": don,
        "active_offer": active_offer,
        "matched_ngos": matched_ngos[:3],
    }


@app.get("/supplier/donations", tags=["Food Suppliers"])
async def get_supplier_donations(
    category: Optional[str] = Query(None, description="Filter by food category"),
    status: Optional[str] = Query(None, description="Filter: listed|offered|accepted|cancelled"),
    limit: int = Query(50, ge=1, le=200),
):
    """
    Returns all persistent supplier donations ordered by newest first.
    Includes the most recent offer for each donation.
    """
    _db.expire_stale_offers()
    donations = _db.list_donations(status=status)
    if category:
        donations = [d for d in donations if d.get("category") == category]

    # Enrich each donation with its latest offer and full offer history
    result = []
    for d in donations[:limit]:
        offers = _db.get_offers_for_donation(d["id"])
        latest = offers[0] if offers else None
        rejected_ids = _db.get_rejected_ngos_for_donation(d["id"])
        result.append({
            **d,
            "latest_offer": latest,
            "offers": offers,
            "rejected_ngo_ids": rejected_ids,
        })

    accepted_dons = [d for d in donations if d["status"] == "accepted"]
    accepted_kg = sum(float(d["quantity_kg"]) for d in accepted_dons)
    accepted_servings = int(round(accepted_kg * 2.0))
    accepted_val_inr = round(
        sum(float(d["quantity_kg"]) * 2.0 * _VAL_MULT.get(d.get("category", ""), 75.0) for d in accepted_dons),
        0,
    )
    active_ngos = len({
        o["ngo_id"]
        for d in accepted_dons
        for o in _db.get_offers_for_donation(d["id"])
        if o.get("status") == "accepted"
    })
    return {
        "metrics": {
            "total_count": len(donations),
            "accepted_count": len(accepted_dons),
            "accepted_kg": round(accepted_kg, 1),
            "total_donations_count": len(donations),
            "total_kg_rescued": round(accepted_kg, 1),
            "total_servings_fed": accepted_servings,
            "total_value_inr": accepted_val_inr,
            "total_co2_saved_kg": round(accepted_kg * 2.5, 1),
            "active_connected_ngos": active_ngos,
            "note": "accepted means NGO confirmed offer; delivery not yet verified.",
        },
        "count": len(result),
        "donations": result,
    }


@app.get("/supplier/donations/{donation_id}", tags=["Food Suppliers"])
async def get_supplier_donation(donation_id: str):
    """Return a single donation with full offer history."""
    don = _db.get_donation(donation_id)
    if not don:
        raise HTTPException(status_code=404, detail=f"Donation '{donation_id}' not found.")
    offers = _db.get_offers_for_donation(donation_id)
    cap_row = _db.get_ngo_capacity(offers[0]["ngo_id"]) if offers else None
    return {
        "donation": don,
        "offers": offers,
        "current_ngo_capacity": cap_row,
    }


@app.post("/supplier/donations/{donation_id}/cancel", tags=["Food Suppliers"])
async def cancel_supplier_donation(donation_id: str):
    """Donor cancels a donation. Releases any pending reservation."""
    ok = _db.cancel_donation(donation_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Donation '{donation_id}' not found.")
    don = _db.get_donation(donation_id)
    return {
        "message": f"Donation '{donation_id}' cancelled; any reservation has been released.",
        "donation": don,
    }


@app.get("/supplier/nearest-ngos", tags=["Food Suppliers"])
async def get_nearest_ngos_for_supplier_location(
    lat: float = Query(18.5204, description="Supplier Latitude"),
    lon: float = Query(73.8567, description="Supplier Longitude"),
    category: str = Query("cooked_meals", description="Food category"),
    quantity_kg: float = Query(0.0, ge=0.0, description="Batch size to check capacity against"),
    limit: int = Query(5, ge=1, le=16),
):
    """
    Returns ranked nearest verified Pune NGOs for a donor location.
    Only NGOs that accept the food category are returned.
    remaining_capacity_kg reflects live reservations from the SQLite store.
    """
    matched = match_nearest_ngos_for_supplier(lat, lon, category, quantity_kg=quantity_kg, top_n=limit)
    return {
        "location": [lat, lon],
        "category": category,
        "count": len(matched),
        "nearest_ngos": matched,
        "note": "Only category-compatible NGOs are listed. remaining_capacity_kg accounts for active reservations.",
    }


@app.patch("/supplier/donations/{donation_id}/status", tags=["Food Suppliers"])
async def update_supplier_donation_status(donation_id: str, req: SupplierStatusUpdateRequest):
    """
    Manual status update for legacy in-memory supplier donations.
    For persistent offer-workflow donations, use the /offers/ endpoints instead.
    """
    for d in _supplier_donations:
        if d["id"] == donation_id:
            d["status"] = req.status
            if req.notes:
                d["status_notes"] = req.notes
            return {
                "message": f"Donation '{donation_id}' status updated to '{req.status}'",
                "donation": d,
            }
    raise HTTPException(status_code=404, detail=f"Supplier donation '{donation_id}' not found.")


# ---------------------------------------------------------------------------
# Offer workflow endpoints — NGO accept/reject
# ---------------------------------------------------------------------------
@app.get("/offers/{offer_id}", tags=["Offers"])
async def get_offer(offer_id: str):
    """Return a single offer by ID."""
    offer = _db.get_offer(offer_id)
    if not offer:
        raise HTTPException(status_code=404, detail=f"Offer '{offer_id}' not found.")
    return {"offer": offer}


@app.post("/offers/{offer_id}/accept", tags=["Offers"])
async def accept_offer(offer_id: str):
    """
    NGO accepts its pending offer.
    The capacity reservation made at offer creation is kept (not deducted twice).
    Returns HTTP 409 if the offer has expired or is already in a terminal state.

    Demo note: authentication is not enforced; any caller can accept any offer.
    In a production system this endpoint would verify the caller's NGO identity.
    """
    _db.expire_stale_offers()
    try:
        offer = _db.accept_offer(offer_id)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    don = _db.get_donation(offer["donation_id"])
    cap = _db.get_ngo_capacity(offer["ngo_id"])
    return {
        "message": f"Offer '{offer_id}' accepted. Donation confirmed with {offer['ngo_name']}.",
        "offer": offer,
        "donation": don,
        "ngo_capacity_after": cap,
    }


@app.post("/offers/{offer_id}/reject", tags=["Offers"])
async def reject_offer(offer_id: str, req: OfferRespondRequest = None):
    """
    NGO rejects its pending offer.
    Releases the reservation exactly once and re-lists the donation.
    Returns HTTP 409 if the offer is not in pending state.
    Idempotent: calling reject twice returns the same result without double-releasing.

    After rejection the system attempts to match the donation to the next eligible NGO.

    Demo note: authentication is not enforced.
    """
    _db.expire_stale_offers()
    notes = (req.notes if req else None) or ""
    try:
        offer = _db.reject_offer(offer_id, notes=notes)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    don = _db.get_donation(offer["donation_id"])
    cap = _db.get_ngo_capacity(offer["ngo_id"])

    # Attempt to find a new NGO
    new_offer = None
    retry_message = "No other eligible NGO with sufficient remaining capacity was found."
    if don and don["status"] == "listed":
        rejected_ngo_ids = _db.get_rejected_ngos_for_donation(don["id"])
        lat = don.get("lat") or 18.5204
        lon = don.get("lon") or 73.8567
        candidates = match_nearest_ngos_for_supplier(
            lat, lon, don["category"], quantity_kg=float(don["quantity_kg"]), top_n=10
        )
        eligible = [
            n for n in candidates
            if n["has_capacity"] and n["id"] not in rejected_ngo_ids
        ]
        if eligible:
            top = eligible[0]
            try:
                new_offer = _db.create_offer(
                    donation_id=don["id"],
                    ngo_id=top["id"],
                    ngo_name=top["name"],
                    quantity_kg=float(don["quantity_kg"]),
                )
                retry_message = (
                    f"New offer sent to {top['name']} ({top['distance_km']} km). "
                    f"Expires in {_db.OFFER_TIMEOUT_SECONDS // 60} min."
                )
                don = _db.get_donation(don["id"])  # refresh status
            except ValueError as e:
                retry_message = str(e)

    return {
        "message": f"Offer '{offer_id}' rejected. {retry_message}",
        "rejected_offer": offer,
        "donation": don,
        "new_offer": new_offer,
        "ngo_capacity_after": cap,
    }


@app.get("/ngo/{ngo_id}/offers", tags=["Offers"])
async def get_ngo_pending_offers(ngo_id: str):
    """
    Return all non-expired pending offers directed to this NGO.
    Stale offers are expired and their reservations released before the query.
    """
    pending = _db.get_pending_offers_for_ngo(ngo_id)
    cap = _db.get_ngo_capacity(ngo_id)
    return {
        "ngo_id": ngo_id,
        "ngo_capacity": cap,
        "pending_count": len(pending),
        "pending_offers": pending,
        "offer_timeout_seconds": _db.OFFER_TIMEOUT_SECONDS,
        "offer_timeout_label": f"{_db.OFFER_TIMEOUT_SECONDS // 60} min (demo assumption)",
    }


@app.get("/ngo/capacities", tags=["Offers"])
async def get_all_ngo_capacities():
    """Return physical and remaining capacity for all NGOs from the persistent store."""
    _db.expire_stale_offers()
    caps = _db.get_all_ngo_capacities()
    return {
        "count": len(caps),
        "capacities": caps,
        "note": "remaining_kg = physical_capacity_kg - reserved_kg (from active pending/accepted offers)",
    }


@app.get("/health", tags=["Meta"])
async def health():
    """Liveness probe."""
    return {
        "status": "ok",
        "version": "3.0.0",
        "instances_stored": len(_instances),
        "needy_requests": len(_needy_requests),
        "active_weather_override": _active_weather_override is not None,
        "offer_timeout_seconds": _db.OFFER_TIMEOUT_SECONDS,
        "db_path": _db.DB_PATH,
        "auth_note": "Demo tokens — not for production use.",
    }
