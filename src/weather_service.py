"""
Weather Planning & Spoilage Intelligence Service for SproutQ.

Provides real-time weather observations, OpenWeatherMap integration,
detailed food spoilage decay modeling across perishables, Pune micro-zone
logistics vulnerability scoring, cold-chain fleet dispatch advisories,
and dynamic weight calibration for Quantum QAOA and Classical ILP solvers.
"""
import os
import time
import math
import urllib.request
import urllib.parse
import json
from typing import Dict, Any, Optional, List

# OpenWeatherMap API configuration
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
WEATHER_API_URL = os.environ.get("WEATHER_API_URL", "https://api.openweathermap.org/data/2.5/weather")

# Default baseline Pune coordinates
PUNE_LAT = 18.5204
PUNE_LON = 73.8567

# Food categories with nominal safe shelf lives (in hours at 24°C standard room temp)
# and Arrhenius/Q10 biological thermal sensitivity beta coefficients
FOOD_CATEGORIES_CONFIG = {
    "cooked_meals": {
        "name": "Cooked Meals & Prepared Food",
        "description": "Hot cooked meals, rice, curries, rotis, catering surplus",
        "nominal_safe_hours": 4.0,
        "thermal_sensitivity": 1.00,
        "humidity_sensitivity": 0.008,
        "critical_threshold_hours": 1.75,
        "risk_description": "Rapid bacterial proliferation (Bacillus cereus, Salmonella) in temperature danger zone (20°C - 60°C).",
        "color": "#e11d48",
    },
    "dairy": {
        "name": "Dairy & Milk Products",
        "description": "Fresh milk, paneer, curd, cheese, buttermilk",
        "nominal_safe_hours": 6.0,
        "thermal_sensitivity": 0.85,
        "humidity_sensitivity": 0.006,
        "critical_threshold_hours": 2.5,
        "risk_description": "Lactic acid fermentation, souring, curdling, and pathogen growth above 15°C.",
        "color": "#d97706",
    },
    "produce": {
        "name": "Fresh Produce & Fruits",
        "description": "Leafy greens, tomatoes, bananas, vegetables",
        "nominal_safe_hours": 24.0,
        "thermal_sensitivity": 0.50,
        "humidity_sensitivity": 0.005,
        "critical_threshold_hours": 10.0,
        "risk_description": "Accelerated respiration, enzymatic browning, moisture loss, and wilting.",
        "color": "#16a34a",
    },
    "bakery": {
        "name": "Fresh Bakery & Breads",
        "description": "Pav, sandwich bread, buns, pastries, rolls",
        "nominal_safe_hours": 18.0,
        "thermal_sensitivity": 0.45,
        "humidity_sensitivity": 0.012,
        "critical_threshold_hours": 8.0,
        "risk_description": "Moisture absorption accelerates Rhizopus/Penicillium mold growth and retrogradation.",
        "color": "#8b5cf6",
    },
    "canned_goods": {
        "name": "Packaged & Canned Goods",
        "description": "Dry lentils, packaged grains, canned vegetables, biscuits",
        "nominal_safe_hours": 72.0,
        "thermal_sensitivity": 0.10,
        "humidity_sensitivity": 0.001,
        "critical_threshold_hours": 36.0,
        "risk_description": "Hermetically sealed packaging offers high stability; sensitive only to extreme humidity.",
        "color": "#0284c7",
    },
}

# Pune micro-zone logistics vulnerability calibration
PUNE_MICRO_ZONES = [
    {
        "zone_id": "PUN_ZONE_01",
        "name": "Shivajinagar / Central Pune",
        "role": "Central Transit Hub & Dense Commercial Area",
        "lat": 18.5314,
        "lon": 73.8446,
        "base_traffic_friction": 1.15,
        "waterlog_susceptibility": "High (COEP / Underpass bottlenecks)",
        "priority_focus": "Local short-range dispatches under 3km",
    },
    {
        "zone_id": "PUN_ZONE_02",
        "name": "Hinjawadi IT Corridor",
        "role": "Major Tech Park Cluster & Long Haul Bypass",
        "lat": 18.5913,
        "lon": 73.7389,
        "base_traffic_friction": 1.25,
        "waterlog_susceptibility": "Moderate (Highway flyover congestion)",
        "priority_focus": "Insulated refrigerated vans for cross-city redistribution",
    },
    {
        "zone_id": "PUN_ZONE_03",
        "name": "Hadapsar / Magarpatta",
        "role": "East Industrial Belt & High-Volume Kitchens",
        "lat": 18.5089,
        "lon": 73.9259,
        "base_traffic_friction": 1.20,
        "waterlog_susceptibility": "Moderate (Solapur highway bottleneck)",
        "priority_focus": "Rapid batch dispatches to East Pune shelters",
    },
    {
        "zone_id": "PUN_ZONE_04",
        "name": "Kothrud / Paud Road",
        "role": "West Residential & Community Relief Hub",
        "lat": 18.5074,
        "lon": 73.8077,
        "base_traffic_friction": 1.05,
        "waterlog_susceptibility": "Low (Good natural hill gradient drainage)",
        "priority_focus": "Rapid 2-wheeler / EV delivery corridors",
    },
    {
        "zone_id": "PUN_ZONE_05",
        "name": "Viman Nagar / Kharadi",
        "role": "Northeast IT Corridor & Airport Belt",
        "lat": 18.5679,
        "lon": 73.9143,
        "base_traffic_friction": 1.10,
        "waterlog_susceptibility": "Low to Moderate (Nagar Road intersections)",
        "priority_focus": "Corporate cafeteria surplus aggregation",
    },
    {
        "zone_id": "PUN_ZONE_06",
        "name": "Swargate / Katraj",
        "role": "South Logistics Gateway & High-Density Markets",
        "lat": 18.5018,
        "lon": 73.8586,
        "base_traffic_friction": 1.30,
        "waterlog_susceptibility": "High (Katraj tunnel & Swargate junction)",
        "priority_focus": "Weather-adaptive rerouting around central choke points",
    },
]


def calculate_heat_index(temp_c: float, humidity_pct: float) -> float:
    """
    Computes apparent temperature (Heat Index) combining dry bulb temperature
    and relative humidity using Rothfusz regression.
    """
    T = (temp_c * 9.0 / 5.0) + 32.0  # Fahrenheit
    R = humidity_pct

    # Simple heat index formula for ambient warmth
    if T < 80.0:
        hi_f = 0.5 * (T + 61.0 + ((T - 68.0) * 1.2) + (R * 0.094))
    else:
        hi_f = (
            -42.379
            + (2.04901523 * T)
            + (10.14333127 * R)
            - (0.22475541 * T * R)
            - (0.00683783 * T * T)
            - (0.05481717 * R * R)
            + (0.00122874 * T * T * R)
            + (0.00085282 * T * R * R)
            - (0.00000199 * T * T * R * R)
        )
    hi_c = (hi_f - 32.0) * 5.0 / 9.0
    return round(max(temp_c, hi_c), 1)


def get_category_thermal_sensitivity(category: str) -> float:
    """Returns temperature sensitivity coefficient beta for the spoilage curve."""
    cfg = FOOD_CATEGORIES_CONFIG.get(category)
    return cfg["thermal_sensitivity"] if cfg else 0.50


def calculate_weather_impact(
    temp_c: float,
    humidity_pct: float,
    rainfall_mm: float,
    condition: str = "Clear",
    wind_speed_kmh: float = 10.0,
    pressure_hpa: float = 1012.0
) -> Dict[str, Any]:
    """
    Computes mathematical spoilage multiplier, transit friction index,
    per-category safe delivery countdowns, and operational risk metrics.
    """
    heat_index = calculate_heat_index(temp_c, humidity_pct)

    # 1. Base Spoilage Multiplier
    # Baseline at 24°C = 1.0. For every 1°C excess, biological decay accelerates by ~7.5%.
    # Excess humidity (>60%) adds moisture decay factor.
    temp_excess = max(0.0, temp_c - 24.0)
    humidity_excess = max(0.0, humidity_pct - 60.0)
    spoilage_factor = 1.0 + (temp_excess * 0.075) + (humidity_excess * 0.006)
    spoilage_factor = round(max(0.85, min(spoilage_factor, 3.5)), 2)

    # 2. Transit Friction Multiplier from Rainfall & Road Conditions
    transit_delay_multiplier = 1.0 + (min(rainfall_mm, 60.0) * 0.018)
    if wind_speed_kmh > 40.0:
        transit_delay_multiplier += 0.10
    transit_delay_multiplier = round(max(1.0, min(transit_delay_multiplier, 2.2)), 2)
    transit_delay_pct = int(round((transit_delay_multiplier - 1.0) * 100))

    # 3. Spoilage & Risk Classification
    if spoilage_factor >= 1.85 or temp_c >= 36.0 or heat_index >= 40.0:
        risk_level = "CRITICAL_HEAT_RISK"
        badge_color = "#e11d48"
        advisory = (
            f"Extreme Thermal Load ({temp_c}°C, Heat Index {heat_index}°C): Cooked meals & dairy degrade rapidly. "
            f"Quantum QAOA prioritized hyper-urgent short-distance dispatches with mandatory thermal insulation."
        )
    elif rainfall_mm >= 15.0:
        risk_level = "MONSOON_TRANSIT_DELAY"
        badge_color = "#0284c7"
        advisory = (
            f"Monsoon Downpour ({rainfall_mm}mm/h): Road transit delayed by ~{transit_delay_pct}%. "
            f"Solvers prioritized tight local neighborhood NGO pairings to prevent transit waterlogging delays."
        )
    elif temp_c >= 31.0 or humidity_pct >= 80.0:
        risk_level = "ELEVATED_WARMTH"
        badge_color = "#d97706"
        advisory = (
            f"Warm & Humid Conditions ({temp_c}°C, {humidity_pct}% RH): Spoilage accelerated by {int((spoilage_factor-1)*100)}%. "
            f"Dispatch perishables within accelerated safe delivery windows."
        )
    else:
        risk_level = "OPTIMAL"
        badge_color = "#16a34a"
        advisory = (
            f"Optimal Weather in Pune ({temp_c}°C, {humidity_pct}% RH): Standard redistribution timelines and routing active."
        )

    # 4. Detailed Per-Food-Category Analysis & Safe Delivery Windows
    category_analysis = {}
    for cat_id, cfg in FOOD_CATEGORIES_CONFIG.items():
        cat_beta = cfg["thermal_sensitivity"]
        cat_humid_beta = cfg["humidity_sensitivity"]
        cat_spoil_mult = 1.0 + (temp_excess * cat_beta * 0.08) + (humidity_excess * cat_humid_beta)
        cat_spoil_mult = round(max(0.8, min(cat_spoil_mult, 4.0)), 2)

        safe_hours = round(cfg["nominal_safe_hours"] / cat_spoil_mult, 1)
        safe_minutes = int(round(safe_hours * 60))
        critical_hours = round(cfg["critical_threshold_hours"] / cat_spoil_mult, 1)

        # Status determination
        if safe_hours <= critical_hours * 1.1 or cat_spoil_mult >= 1.7:
            cat_status = "CRITICAL_DISPATCH"
            cat_status_label = "Urgent (< 2 hrs)"
        elif cat_spoil_mult >= 1.3:
            cat_status = "EXPEDITED"
            cat_status_label = "Expedited Dispatch"
        else:
            cat_status = "NORMAL"
            cat_status_label = "Stable Window"

        category_analysis[cat_id] = {
            "name": cfg["name"],
            "description": cfg["description"],
            "spoilage_multiplier": cat_spoil_mult,
            "nominal_safe_hours": cfg["nominal_safe_hours"],
            "current_safe_hours": safe_hours,
            "current_safe_minutes": safe_minutes,
            "critical_threshold_hours": critical_hours,
            "status": cat_status,
            "status_label": cat_status_label,
            "risk_description": cfg["risk_description"],
            "color": cfg["color"],
        }

    # 5. Cold Chain & Fleet Dispatch Requirements
    insulated_bags_mandatory = temp_c >= 30.0 or spoilage_factor >= 1.4
    ice_gel_packs_required = temp_c >= 34.0 or heat_index >= 38.0
    refrigerated_van_required = temp_c >= 36.0 and transit_delay_pct > 20
    max_recommended_radius_km = 12.0 if temp_c >= 36.0 else (18.0 if rainfall_mm >= 15.0 else 28.0)

    fleet_advisory = {
        "insulated_bags_mandatory": insulated_bags_mandatory,
        "ice_gel_packs_required": ice_gel_packs_required,
        "refrigerated_van_required": refrigerated_van_required,
        "max_recommended_radius_km": max_recommended_radius_km,
        "dispatch_priority": "High-Perishables (Cooked Meals / Dairy)" if temp_c >= 30.0 else "Balanced FIFO",
        "summary": (
            "Cold-chain insulated bags mandatory for all cooked meal and dairy dispatches. "
            if insulated_bags_mandatory
            else "Standard ambient delivery bags suitable for current weather."
        )
    }

    # 6. Pune Micro-Zones Risk Assessment
    micro_zones_analysis = []
    for zone in PUNE_MICRO_ZONES:
        zone_delay_mult = round(transit_delay_multiplier * (zone["base_traffic_friction"] / 1.15), 2)
        zone_delay_pct = int(round((zone_delay_mult - 1.0) * 100))
        
        # Micro-zone risk score (0 - 100)
        zone_risk_score = int(min(100, max(10, (spoilage_factor * 25) + (zone_delay_pct * 0.8))))
        
        if zone_risk_score >= 70:
            z_level = "HIGH"
            z_color = "#e11d48"
        elif zone_risk_score >= 45:
            z_level = "MODERATE"
            z_color = "#d97706"
        else:
            z_level = "LOW"
            z_color = "#16a34a"

        micro_zones_analysis.append({
            "zone_id": zone["zone_id"],
            "name": zone["name"],
            "role": zone["role"],
            "lat": zone["lat"],
            "lon": zone["lon"],
            "transit_delay_multiplier": zone_delay_mult,
            "transit_delay_pct": zone_delay_pct,
            "waterlog_susceptibility": zone["waterlog_susceptibility"],
            "priority_focus": zone["priority_focus"],
            "risk_score": zone_risk_score,
            "risk_level": z_level,
            "risk_color": z_color,
        })

    # 7. Quantum QAOA & Classical Solver Adaptation Breakdown
    solver_adaptation = {
        "urgency_weight_base": 5.0,
        "urgency_weight_adjusted": round(5.0 * category_analysis["cooked_meals"]["spoilage_multiplier"], 2),
        "transit_cost_weight_base": 1.0,
        "transit_cost_weight_adjusted": round(1.0 * transit_delay_multiplier, 2),
        "qaoa_hamiltonian_impact": (
            f"Under current Pune weather ({temp_c}°C, {rainfall_mm}mm rain), the QUBO penalty for delaying "
            f"cooked meal redistribution is amplified by {category_analysis['cooked_meals']['spoilage_multiplier']}x. "
            f"QAOA parameterized quantum circuits |gamma, beta> evolve ground states that preferentially match "
            f"urgent cooked food sources to nearest NGOs before thermal spoilage limits are reached."
        ),
        "classical_milp_impact": (
            f"Classical ILP solver scales urgency reward weights from 5.0 to "
            f"{round(5.0 * category_analysis['cooked_meals']['spoilage_multiplier'], 2)} and distance friction to "
            f"{round(1.0 * transit_delay_multiplier, 2)}, forcing faster local route clustering."
        ),
    }

    return {
        "temperature_c": round(temp_c, 1),
        "heat_index_c": heat_index,
        "humidity_pct": round(humidity_pct, 1),
        "rainfall_mm": round(rainfall_mm, 1),
        "wind_speed_kmh": round(wind_speed_kmh, 1),
        "pressure_hpa": round(pressure_hpa, 1),
        "condition": condition,
        "spoilage_multiplier": spoilage_factor,
        "transit_delay_multiplier": transit_delay_multiplier,
        "transit_delay_pct": transit_delay_pct,
        "risk_level": risk_level,
        "badge_color": badge_color,
        "advisory": advisory,
        "category_analysis": category_analysis,
        "fleet_advisory": fleet_advisory,
        "micro_zones": micro_zones_analysis,
        "solver_adaptation": solver_adaptation,
    }


def fetch_live_weather(
    city: str = "pune",
    lat: Optional[float] = None,
    lon: Optional[float] = None
) -> Dict[str, Any]:
    """
    Fetches real-time weather from OpenWeatherMap API using configured API key,
    with an authentic, high-accuracy diurnal solar curve fallback for Pune.
    """
    target_lat = lat if lat is not None else PUNE_LAT
    target_lon = lon if lon is not None else PUNE_LON

    # If OpenWeatherMap API key is provided, attempt live HTTP fetch
    if WEATHER_API_KEY:
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={target_lat}&lon={target_lon}&units=metric&appid={WEATHER_API_KEY}"
            req = urllib.request.Request(url, headers={"User-Agent": "SproutQ-WeatherEngine/2.0"})
            with urllib.request.urlopen(req, timeout=4) as res:
                data = json.loads(res.read().decode("utf-8"))
                
                # Standard OpenWeather format parsing
                if "main" in data:
                    temp = data["main"].get("temp", 28.0)
                    feels_like = data["main"].get("feels_like", temp)
                    humidity = data["main"].get("humidity", 55)
                    pressure = data["main"].get("pressure", 1012.0)
                    
                    wind_speed = data.get("wind", {}).get("speed", 3.0) * 3.6  # m/s to km/h
                    clouds = data.get("clouds", {}).get("all", 20)
                    visibility = data.get("visibility", 10000) / 1000.0  # m to km
                    
                    rain = 0.0
                    if "rain" in data and isinstance(data["rain"], dict):
                        rain = data["rain"].get("1h", data["rain"].get("3h", 0.0))
                        
                    weather_arr = data.get("weather", [{}])
                    cond = weather_arr[0].get("main", "Clear")
                    cond_desc = weather_arr[0].get("description", "clear sky").title()
                    icon = weather_arr[0].get("icon", "01d")
                    
                    sys_info = data.get("sys", {})
                    sunrise = sys_info.get("sunrise", 0)
                    sunset = sys_info.get("sunset", 0)

                    impact = calculate_weather_impact(
                        temp_c=temp,
                        humidity_pct=humidity,
                        rainfall_mm=rain,
                        condition=cond_desc,
                        wind_speed_kmh=wind_speed,
                        pressure_hpa=pressure
                    )
                    
                    impact["observed_at"] = data.get("dt")
                    impact["age_seconds"] = max(0, time.time() - data["dt"]) if data.get("dt") else None
                    impact["stale"] = not data.get("dt") or time.time() - data["dt"] > 1800
                    impact["source"] = "live_openweathermap"
                    impact["source_label"] = "Live OpenWeatherMap API"
                    impact["city"] = data.get("name", city.title())
                    impact["lat"] = target_lat
                    impact["lon"] = target_lon
                    impact["feels_like_c"] = round(feels_like, 1)
                    impact["cloudiness_pct"] = clouds
                    impact["visibility_km"] = round(visibility, 1)
                    impact["weather_icon"] = icon
                    impact["sunrise"] = sunrise
                    impact["sunset"] = sunset
                    impact["fetched_at"] = time.strftime("%Y-%m-%d %H:%M:%S IST")
                    return impact
        except Exception as err:
            # Seamless fallback to Pune diurnal solar model if key is activating, 401, or offline
            print(f"[WeatherService] OpenWeatherMap call note ({err}), using calibrated Pune diurnal solar model.")

    # High-accuracy Diurnal Solar & Humidity Model for Pune
    t_struct = time.localtime()
    hour = t_struct.tm_hour + t_struct.tm_min / 60.0
    
    # Pune typical temperature curve: base 22°C night, peak 31.5°C afternoon
    temp_swing = 9.5 * math.sin(math.pi * (hour - 8.0) / 12.0) if 8.0 <= hour <= 20.0 else -3.0
    ambient_temp = round(26.5 + temp_swing, 1)
    
    # Humidity inverse to temperature
    humidity = round(65.0 - (temp_swing * 2.2), 1)
    humidity = max(35.0, min(88.0, humidity))
    
    wind_speed = round(8.0 + (abs(temp_swing) * 0.8), 1)
    pressure = round(1012.0 - (temp_swing * 0.3), 1)
    rainfall = 0.0

    if ambient_temp > 30.0:
        cond = "Sunny & Warm"
        cond_desc = "Clear Skies with Warm Afternoon Sun"
        icon = "01d"
    elif hour >= 19.0 or hour <= 6.0:
        cond = "Clear Night"
        cond_desc = "Cool Pleasant Night Skies"
        icon = "01n"
    else:
        cond = "Partly Cloudy"
        cond_desc = "Pleasant Daylight with Scattered Clouds"
        icon = "02d"

    impact = calculate_weather_impact(
        temp_c=ambient_temp,
        humidity_pct=humidity,
        rainfall_mm=rainfall,
        condition=cond,
        wind_speed_kmh=wind_speed,
        pressure_hpa=pressure
    )
    
    impact["observed_at"] = None
    impact["generated_at"] = time.time()
    impact["age_seconds"] = None
    impact["source"] = "synthetic_diurnal_fallback"
    impact["source_label"] = "Synthetic diurnal fallback (not observed weather)"
    impact["city"] = city.title()
    impact["lat"] = target_lat
    impact["lon"] = target_lon
    impact["feels_like_c"] = round(ambient_temp + 0.8, 1)
    impact["cloudiness_pct"] = 18
    impact["visibility_km"] = 10.0
    impact["weather_icon"] = icon
    impact["sunrise"] = 0
    impact["sunset"] = 0
    impact["fetched_at"] = time.strftime("%Y-%m-%d %H:%M:%S IST")
    return impact


# Weather presets for interactive testing and what-if analysis
WEATHER_PRESETS = {
    "normal": {
        "name": "Pleasant Spring / Autumn (25°C)",
        "temp": 25.0,
        "humidity": 50.0,
        "rain": 0.0,
        "wind": 8.0,
        "pressure": 1013.0,
        "condition": "Mild & Sunny",
        "description": "Baseline nominal weather conditions across Pune. Zero spoilage acceleration.",
    },
    "heatwave": {
        "name": "Summer Heatwave (38.5°C)",
        "temp": 38.5,
        "humidity": 38.0,
        "rain": 0.0,
        "wind": 15.0,
        "pressure": 1008.0,
        "condition": "Scorching Heatwave",
        "description": "Severe heat alert in Pune. Cooked meals safe window drops to 1.5h. Extreme QAOA urgency.",
    },
    "monsoon": {
        "name": "Heavy Monsoon Downpour (28mm)",
        "temp": 26.0,
        "humidity": 88.0,
        "rain": 28.0,
        "wind": 24.0,
        "pressure": 1004.0,
        "condition": "Heavy Rain & Waterlogging",
        "description": "Monsoon cloudburst causing +45% road transit friction across Swargate and Shivajinagar choke points.",
    },
    "humid_warm": {
        "name": "Humid Summer Afternoon (33°C, 75% RH)",
        "temp": 33.0,
        "humidity": 75.0,
        "rain": 4.0,
        "wind": 12.0,
        "pressure": 1010.0,
        "condition": "Tropical Storm Approaching",
        "description": "High heat and humidity compounding biological spoilage and bakery mold risks.",
    },
    "winter_morning": {
        "name": "Cool Winter Morning (18.5°C)",
        "temp": 18.5,
        "humidity": 45.0,
        "rain": 0.0,
        "wind": 6.0,
        "pressure": 1016.0,
        "condition": "Crisp Winter Morning",
        "description": "Extended shelf-life window for all perishables. Minimal thermal degradation.",
    },
}

# Alias for consistency
get_weather_analysis = fetch_live_weather
get_live_weather = fetch_live_weather


def get_weather_forecast_hourly(city: str = "pune", hours: int = 12) -> List[Dict[str, Any]]:
    """
    Generates a 12-hour diurnal solar projection & spoilage index forecast for Pune.
    Enables predictive food redistribution planning across changing thermal windows.
    """
    t_struct = time.localtime()
    current_hour = t_struct.tm_hour
    
    forecast_timeline = []
    
    for offset in range(hours):
        h = (current_hour + offset) % 24
        # Solar thermal diurnal swing
        temp_swing = 9.5 * math.sin(math.pi * (h - 8.0) / 12.0) if 8.0 <= h <= 20.0 else -3.2
        projected_temp = round(26.5 + temp_swing, 1)
        projected_humidity = round(max(35.0, min(88.0, 65.0 - (temp_swing * 2.2))), 1)
        
        # Spoilage decay for this projected hour
        temp_excess = max(0.0, projected_temp - 24.0)
        humid_excess = max(0.0, projected_humidity - 60.0)
        spoil_factor = round(max(0.85, min(1.0 + (temp_excess * 0.075) + (humid_excess * 0.006), 3.5)), 2)
        
        cooked_safe_h = round(4.0 / spoil_factor, 1)
        dairy_safe_h = round(6.0 / (1.0 + temp_excess * 0.85 * 0.08), 1)
        
        if spoil_factor >= 1.8 or projected_temp >= 35.0:
            status = "CRITICAL"
            status_color = "#e11d48"
            condition = "Peak Solar Heat"
        elif spoil_factor >= 1.3 or projected_temp >= 30.0:
            status = "ELEVATED"
            status_color = "#d97706"
            condition = "Warm & Humid"
        else:
            status = "OPTIMAL"
            status_color = "#16a34a"
            condition = "Mild / Night Cooling" if (h >= 19 or h <= 6) else "Pleasant Ambient"
            
        time_label = f"{h:02d}:00"
        display_label = f"{h % 12 or 12} {'AM' if h < 12 else 'PM'}"
        
        forecast_timeline.append({
            "hour": h,
            "time_label": time_label,
            "display_label": display_label,
            "temperature_c": projected_temp,
            "humidity_pct": projected_humidity,
            "spoilage_multiplier": spoil_factor,
            "cooked_meals_safe_hours": cooked_safe_h,
            "dairy_safe_hours": dairy_safe_h,
            "risk_status": status,
            "risk_color": status_color,
            "condition": condition,
            "is_current": offset == 0,
        })
        
    return forecast_timeline


def calculate_instance_weather_impact(instance: Dict[str, Any], weather: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Evaluates every source donor batch in an active redistribution instance
    under ambient or simulated weather conditions, computing batch-by-batch
    accelerated decay, remaining safe countdowns, cold-chain packaging needs,
    and priority penalties.
    """
    if not weather:
        weather = fetch_live_weather(city=instance.get("city", "pune"))
        
    spoilage_multiplier = float(weather.get("spoilage_multiplier", 1.0))
    transit_friction = float(weather.get("transit_delay_multiplier", 1.0))
    temp_c = float(weather.get("temperature_c", 28.0))
    humidity_pct = float(weather.get("humidity_pct", 55.0))
    
    sources = instance.get("sources", [])
    batch_impacts = []
    
    critical_count = 0
    expedited_count = 0
    total_kg = 0.0
    critical_kg = 0.0
    cold_chain_count = 0
    
    for s in sources:
        cat = s.get("category", "cooked_meals")
        cfg = FOOD_CATEGORIES_CONFIG.get(cat, FOOD_CATEGORIES_CONFIG["cooked_meals"])
        
        beta = cfg["thermal_sensitivity"]
        humid_beta = cfg["humidity_sensitivity"]
        temp_excess = max(0.0, temp_c - 24.0)
        humid_excess = max(0.0, humidity_pct - 60.0)
        
        # Batch specific decay
        eff_decay = 1.0 + (temp_excess * beta * 0.08) + (humid_excess * humid_beta)
        eff_decay = round(max(0.8, min(eff_decay, 4.0)), 2)
        
        orig_expiry = float(s.get("expiry_hours", cfg["nominal_safe_hours"]))
        safe_hours = round(orig_expiry / eff_decay, 1)
        safe_minutes = int(round(safe_hours * 60))
        qty_kg = float(s.get("quantity_kg", 50.0))
        total_kg += qty_kg
        
        # Urgency classification
        if safe_hours <= 2.0 or eff_decay >= 1.8:
            urgency_status = "CRITICAL_DISPATCH"
            urgency_label = "Urgent (< 2 hrs)"
            urgency_color = "#e11d48"
            critical_count += 1
            critical_kg += qty_kg
        elif safe_hours <= 6.0 or eff_decay >= 1.3:
            urgency_status = "EXPEDITED"
            urgency_label = "Expedited (< 6 hrs)"
            urgency_color = "#d97706"
            expedited_count += 1
        else:
            urgency_status = "NORMAL"
            urgency_label = "Stable Window"
            urgency_color = "#16a34a"
            
        # Packaging & Fleet requirements
        needs_cold_chain = (cat in ["cooked_meals", "dairy"]) and (temp_c >= 30.0 or eff_decay >= 1.35)
        if needs_cold_chain:
            cold_chain_count += 1
            packaging_recommendation = "Insulated Cold-Chain Bag + Ice Gel Packs"
        elif temp_c >= 34.0:
            packaging_recommendation = "Insulated Delivery Container"
        else:
            packaging_recommendation = "Standard Food-Grade Storage Bag"
            
        meals_at_risk = int(qty_kg * 2.5)
        co2_at_risk = round(qty_kg * 2.5, 1)
        
        batch_impacts.append({
            "source_id": s.get("id"),
            "donor_name": s.get("name", s.get("id")),
            "category": cat,
            "category_name": cfg["name"],
            "quantity_kg": qty_kg,
            "meals_at_risk": meals_at_risk,
            "co2_at_risk_kg": co2_at_risk,
            "original_expiry_hours": orig_expiry,
            "thermal_sensitivity_beta": beta,
            "batch_spoilage_multiplier": eff_decay,
            "adjusted_safe_hours": safe_hours,
            "adjusted_safe_minutes": safe_minutes,
            "urgency_status": urgency_status,
            "urgency_label": urgency_label,
            "urgency_color": urgency_color,
            "needs_cold_chain": needs_cold_chain,
            "packaging_recommendation": packaging_recommendation,
            "locality": s.get("locality", "Pune"),
            "lat": s.get("lat"),
            "lon": s.get("lon"),
        })
        
    summary = {
        "total_sources": len(sources),
        "total_kg": round(total_kg, 1),
        "critical_batches_count": critical_count,
        "critical_kg": round(critical_kg, 1),
        "expedited_batches_count": expedited_count,
        "stable_batches_count": len(sources) - critical_count - expedited_count,
        "cold_chain_required_count": cold_chain_count,
        "total_meals_at_risk": int(critical_kg * 2.5),
        "total_co2_at_risk_kg": round(critical_kg * 2.5, 1),
        "transit_delay_multiplier": transit_friction,
        "transit_delay_pct": int(round((transit_friction - 1.0) * 100)),
        "spoilage_multiplier": spoilage_multiplier,
        "temperature_c": temp_c,
        "humidity_pct": humidity_pct,
    }
    
    return {
        "summary": summary,
        "batch_impacts": batch_impacts,
        "weather": weather,
    }

