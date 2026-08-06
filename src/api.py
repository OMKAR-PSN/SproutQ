"""
FastAPI service for the SproutQ Quantum-Assisted Food Redistribution Platform.

Includes:
- Dual-role authentication (Admin for NGO Owners / Food Suppliers, User for Needy / Beneficiaries)
- Pune-priority city networks & full 16+ verified Pune Food NGOs database
- Real-time weather integration (thermal spoilage multiplier & monsoon rain transit friction)
- Quantum QAOA (simulated on Qiskit) and Classical ILP solvers with weather-aware optimization
- Live needy-user request pinning on Leaflet map with instant relief-center matching
"""

import sys
import os
import uuid
import asyncio
import random
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, List, Dict, Any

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

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(
    title="SproutQ Food Redistribution Platform API",
    description=(
        "Dual-portal quantum-assisted food redistribution platform across Indian metropolitan cities, "
        "featuring Pune-priority verified NGO network and real-time weather-based logistics planning."
    ),
    version="2.5.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# In-memory stores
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
# Supplier & NGO Proximity Helper
# ---------------------------------------------------------------------------
def match_nearest_ngos_for_supplier(lat: float, lon: float, category: str, top_n: int = 3) -> List[Dict[str, Any]]:
    """
    Ranks verified Pune NGOs by proximity to the donor's coordinates, prioritizing category compatibility.
    """
    pune_ngos = generate_data.get_all_pune_ngos()
    candidates = []
    for ngo in pune_ngos:
        cat_match = category in ngo.get("accepted_categories", [])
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
            "storage_capacity_kg": ngo.get("storage_capacity_kg", 200),
            "beneficiaries": ngo.get("beneficiaries", 200),
            "accepted_categories": ngo.get("accepted_categories", []),
            "category_compatible": cat_match,
            "eta_minutes": max(8, int(dist * 3.2)),
        })
    # Sort by category compatibility first, then ascending distance
    candidates.sort(key=lambda x: (not x["category_compatible"], x["distance_km"]))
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
def _run_classical_solver(instance: dict, weather: dict) -> dict:
    return classical_solver.solve(instance, weather=weather)


def _run_quantum_solver(instance: dict, reps: int, weather: dict) -> dict:
    qp, var_names = quantum_solver.build_qubo(instance, weather=weather)
    n_qubits = qp.get_num_binary_vars()

    result, runtime = quantum_solver.solve_qaoa(qp, reps=reps)
    assignments = quantum_solver.decode_result(result, var_names, instance)

    return {
        "objective_value": round(result.fval, 2),
        "runtime_sec": round(runtime, 4),
        "n_qubits": n_qubits,
        "assignments": assignments,
        "status": (
            result.status.name
            if hasattr(result.status, "name")
            else str(result.status)
        ),
        "weather_applied": weather,
    }


def _run_comparison(instance: dict, weather: dict) -> dict:
    # 1. Classical ILP
    classical = classical_solver.solve(instance, weather=weather)

    # 2. Build QUBO with weather weights
    qp, var_names = quantum_solver.build_qubo(instance, weather=weather)
    n_qubits = qp.get_num_binary_vars()

    # 3. Vectorized exact binary ground truth
    exact = quantum_solver.solve_exact_binary(qp)

    # 4. QAOA simulated solve
    qaoa_result, qaoa_runtime = quantum_solver.solve_qaoa(qp)
    qaoa_assignments = quantum_solver.decode_result(qaoa_result, var_names, instance)

    optimality_gap_pct = 0.0
    if exact["objective_value"]:
        optimality_gap_pct = round(
            100.0 * (exact["objective_value"] - qaoa_result.fval)
            / abs(exact["objective_value"]),
            2,
        )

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
        },
        "exact_binary": {
            "objective_value": exact["objective_value"],
            "runtime_sec": exact["runtime_sec"],
            "assignment": exact["assignment"],
        },
        "qaoa": {
            "objective_value": round(qaoa_result.fval, 2),
            "runtime_sec": round(qaoa_runtime, 4),
            "assignments": qaoa_assignments,
            "status": (
                qaoa_result.status.name
                if hasattr(qaoa_result.status, "name")
                else str(qaoa_result.status)
            ),
        },
        "comparison": {
            "exact_optimum": exact["objective_value"],
            "qaoa_result": round(qaoa_result.fval, 2),
            "optimality_gap_pct": optimality_gap_pct,
            "exact_runtime_sec": exact["runtime_sec"],
            "qaoa_runtime_sec": round(qaoa_runtime, 4),
            "classical_ilp_runtime_sec": classical["runtime_sec"],
        },
    }


@app.post("/solve/classical", tags=["Solve"])
async def solve_classical(req: InstanceIdRequest):
    """Run classical ILP solver with weather-aware spoilage & transit friction."""
    instance = _get_instance(req.instance_id)
    weather = _get_effective_weather(req.weather)

    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            _executor,
            lambda: _run_classical_solver(instance, weather),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Classical solver failed: {exc}",
        )

    return {
        "instance_id": req.instance_id,
        "solver": "classical_ilp",
        "weather": weather,
        **result,
    }


@app.post("/solve/quantum", tags=["Solve"])
async def solve_quantum(req: QuantumSolveRequest):
    """Run QAOA solver (guarded by 20 qubits) with weather-aware objective."""
    instance = _get_instance(req.instance_id)
    _check_qubit_limit(instance)
    weather = _get_effective_weather(req.weather)

    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            _executor,
            lambda: _run_quantum_solver(instance, req.reps, weather),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Quantum solver failed: {exc}",
        )

    return {
        "instance_id": req.instance_id,
        "solver": "qaoa",
        "reps": req.reps,
        "weather": weather,
        **result,
    }


@app.post("/solve/compare", tags=["Solve"])
async def solve_compare(req: InstanceIdRequest):
    """Run Classical ILP, Exact Binary Brute Force, and QAOA on the same instance."""
    instance = _get_instance(req.instance_id)
    _check_qubit_limit(instance)
    weather = _get_effective_weather(req.weather)

    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            _executor,
            lambda: _run_comparison(instance, weather),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {exc}",
        )

    return {
        "instance_id": req.instance_id,
        **result,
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
    """Returns community impact statistics."""
    total_kg_donated = sum(d["source"]["quantity_kg"] for d in _consumer_donations)
    total_needy_served = sum(r["servings_or_kg"] for r in _needy_requests)
    
    kg_rescued = round(total_kg_donated + total_needy_served + 2140.0, 1)
    meals_served = int(kg_rescued * 2.5)
    co2_averted_kg = round(kg_rescued * 2.5, 1)
    active_partners = 42 + len(_consumer_donations) + len(_needy_requests)

    return {
        "kg_rescued": kg_rescued,
        "meals_served": meals_served,
        "co2_averted_kg": co2_averted_kg,
        "active_partners": active_partners,
        "needy_requests_count": len(_needy_requests),
        "donations_count": len(_consumer_donations),
        "recent_needy_requests": _needy_requests[-8:],
        "recent_donations": _consumer_donations[-8:],
    }


# ---------------------------------------------------------------------------
# Food Supplier & Donor Network Endpoints (Weddings, Restaurants & Donors)
# ---------------------------------------------------------------------------
@app.post("/supplier/donate", tags=["Food Suppliers"])
async def supplier_donate(req: SupplierDonationRequest):
    """
    Registers surplus food donation from weddings, restaurants, caterers, corporations, or individuals.
    Automatically calculates financial & carbon valuation, resolves GPS coordinates across Pune,
    matches with the top 3 nearest verified Food NGOs, and assigns the primary relief partner.
    """
    donation_id = f"SUP-DON-{str(uuid.uuid4())[:8].upper()}"
    
    # Resolve coordinates if not provided
    lat = req.lat
    lon = req.lon
    if lat is None or lon is None:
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
            "Wakad": (18.5980, 73.7620),
            "Karve Nagar": (18.4980, 73.8180),
        }
        base = loc_coords.get(req.locality, (18.5204, 73.8567))
        lat, lon = generate_data.random_point_near(base[0], base[1], spread=0.008)

    # Compute top 3 nearest verified Pune NGOs
    matched_ngos = match_nearest_ngos_for_supplier(lat, lon, req.category, top_n=3)
    
    # Assign target NGO (user preference if specified and valid, else top match)
    assigned_ngo = None
    if req.preferred_ngo_id:
        for m in matched_ngos:
            if m["id"] == req.preferred_ngo_id:
                assigned_ngo = m
                break
    if not assigned_ngo and matched_ngos:
        assigned_ngo = matched_ngos[0]

    # Calculate valuation and portions
    qty = round(req.quantity_kg, 1)
    servings = req.servings_count or int(qty * 2.0)
    
    # Category commercial base values per serving/kg
    val_multipliers = {
        "cooked_meals": 85.0,  # ₹85 per meal portion
        "dairy": 65.0,         # ₹65 per kg/liter
        "produce": 40.0,       # ₹40 per kg
        "bakery": 60.0,        # ₹60 per portion/box
        "canned_goods": 90.0,  # ₹90 per unit/kg
    }
    estimated_val = req.estimated_value_inr or round(servings * val_multipliers.get(req.category, 75.0), 0)
    co2_saved = round(qty * 2.5, 1)

    record = {
        "id": donation_id,
        "supplier_name": req.supplier_name,
        "supplier_type": req.supplier_type,
        "category": req.category,
        "dish_name": req.dish_name or f"{req.category.replace('_', ' ').title()} Surplus",
        "quantity_kg": qty,
        "servings_count": servings,
        "food_value_inr": estimated_val,
        "co2_saved_kg": co2_saved,
        "cooked_hours_ago": req.cooked_hours_ago or 1.5,
        "expiry_hours": req.expiry_hours or 6.0,
        "packaging_type": req.packaging_type or "Insulated Food Containers",
        "locality": req.locality,
        "address": req.address or f"{req.locality}, Pune",
        "lat": round(lat, 5),
        "lon": round(lon, 5),
        "contact_person": req.contact_person or "Duty Manager / Host",
        "contact_phone": req.contact_phone,
        "pickup_instructions": req.pickup_instructions or "Pickup via main gate. Staff available to assist with loading.",
        "status": "pending_pickup",
        "assigned_ngo": assigned_ngo,
        "matched_ngos": matched_ngos,
        "timestamp": "Just now",
    }

    _supplier_donations.insert(0, record)

    return {
        "message": f"Surplus donation from '{req.supplier_name}' registered successfully!",
        "donation": record,
        "assigned_ngo": assigned_ngo,
        "matched_ngos": matched_ngos,
    }


@app.get("/supplier/donations", tags=["Food Suppliers"])
async def get_supplier_donations(
    supplier_type: Optional[str] = Query(None, description="Filter by 'wedding' | 'restaurant' | 'corporate' | 'bakery' | 'supermarket' | 'individual'"),
    category: Optional[str] = Query(None, description="Filter by food category"),
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=200)
):
    """
    Returns all registered food supplier donations with connected NGO hubs,
    along with aggregate city-wide donation metrics (kg rescued, ₹ saved, meals fed).
    """
    filtered = _supplier_donations

    if supplier_type:
        filtered = [d for d in filtered if d.get("supplier_type") == supplier_type]
    if category:
        filtered = [d for d in filtered if d.get("category") == category]
    if status:
        filtered = [d for d in filtered if d.get("status") == status]

    total_kg = sum(d["quantity_kg"] for d in _supplier_donations)
    total_servings = sum(d.get("servings_count", int(d["quantity_kg"] * 2)) for d in _supplier_donations)
    total_value = sum(d.get("food_value_inr", 0) for d in _supplier_donations)
    total_co2 = sum(d.get("co2_saved_kg", round(d["quantity_kg"] * 2.5, 1)) for d in _supplier_donations)
    active_connected_ngos = len(set(d["assigned_ngo"]["id"] for d in _supplier_donations if d.get("assigned_ngo")))

    return {
        "metrics": {
            "total_donations_count": len(_supplier_donations),
            "total_kg_rescued": round(total_kg, 1),
            "total_servings_fed": total_servings,
            "total_value_inr": total_value,
            "total_co2_saved_kg": round(total_co2, 1),
            "active_connected_ngos": active_connected_ngos,
        },
        "count": len(filtered),
        "donations": filtered[:limit],
    }


@app.get("/supplier/nearest-ngos", tags=["Food Suppliers"])
async def get_nearest_ngos_for_supplier_location(
    lat: float = Query(18.5204, description="Supplier Latitude"),
    lon: float = Query(73.8567, description="Supplier Longitude"),
    category: str = Query("cooked_meals", description="Food category"),
    limit: int = Query(5, ge=1, le=16)
):
    """
    Returns ranked nearest verified Pune NGOs for arbitrary donor coordinates.
    """
    matched = match_nearest_ngos_for_supplier(lat, lon, category, top_n=limit)
    return {
        "location": [lat, lon],
        "category": category,
        "count": len(matched),
        "nearest_ngos": matched,
    }


@app.patch("/supplier/donations/{donation_id}/status", tags=["Food Suppliers"])
async def update_supplier_donation_status(donation_id: str, req: SupplierStatusUpdateRequest):
    """
    Updates the dispatch status of a supplier donation (e.g. pending_pickup -> ngo_dispatched -> received_at_hub).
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


@app.get("/health", tags=["Meta"])
async def health():
    """Liveness probe."""
    return {
        "status": "ok",
        "version": "2.5.0",
        "instances_stored": len(_instances),
        "needy_requests": len(_needy_requests),
        "active_weather_override": _active_weather_override is not None,
    }
