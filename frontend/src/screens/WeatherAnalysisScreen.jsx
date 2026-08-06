import { useState, useEffect, useCallback } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import {
  Thermometer, Sun, CloudRain, Flame, Wind, Droplets,
  AlertTriangle, ShieldCheck, Clock, CheckCircle2, RotateCcw,
  Sparkles, Layers, Activity, Truck, MapPin, ChevronRight,
  TrendingUp, Compass, ArrowUpRight, Check, Play, Atom,
  Cpu, AlertCircle, Info, Sliders, Box,
} from 'lucide-react';
import { getCategoryColor } from '../utils/colors';

export default function WeatherAnalysisScreen({ onNavigate }) {
  const {
    weather, setWeather, refreshWeather,
    instance, puneSources,
  } = useApp();

  const [activePreset, setActivePreset] = useState(weather.preset || 'live');
  const [customTemp, setCustomTemp] = useState(weather.temperature_c || 28);
  const [customRain, setCustomRain] = useState(weather.rainfall_mm || 0);
  const [customHumidity, setCustomHumidity] = useState(weather.humidity_pct || 55);
  const [customWind, setCustomWind] = useState(weather.wind_speed_kmh || 10);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState('');

  // Forecast state
  const [forecast, setForecast] = useState([]);
  const [loadingForecast, setLoadingForecast] = useState(false);

  // Instance batch impact state
  const [instanceImpact, setInstanceImpact] = useState(null);
  const [loadingImpact, setLoadingImpact] = useState(false);

  // Active view tab inside screen
  const [analysisTab, setAnalysisTab] = useState('overview');

  // Load 12-hour forecast
  const loadForecast = useCallback(async () => {
    setLoadingForecast(true);
    try {
      const res = await api.getWeatherForecast('pune', 12);
      setForecast(res.forecast || []);
    } catch {
      // Fallback local forecast
    } finally {
      setLoadingForecast(false);
    }
  }, []);

  // Load batch impact for current instance or Pune sources
  const loadInstanceImpact = useCallback(async () => {
    setLoadingImpact(true);
    try {
      const target = instance || { city: 'pune', sources: puneSources };
      const res = await api.getInstanceWeatherImpact({
        instance: target,
        weather,
      });
      setInstanceImpact(res);
    } catch {
      // Fallback
    } finally {
      setLoadingImpact(false);
    }
  }, [instance, puneSources, weather]);

  useEffect(() => {
    loadForecast();
  }, [loadForecast]);

  useEffect(() => {
    loadInstanceImpact();
  }, [loadInstanceImpact]);

  // Handle Preset Selection
  const handleApplyPreset = async (presetKey) => {
    setLoading(true);
    setActivePreset(presetKey);
    try {
      if (presetKey === 'live') {
        const res = await api.simulateWeather({});
        setWeather(res.weather);
        setCustomTemp(res.weather.temperature_c);
        setCustomRain(res.weather.rainfall_mm);
        setCustomHumidity(res.weather.humidity_pct);
        setCustomWind(res.weather.wind_speed_kmh || 10);
        setFeedback('Reset to real-time live Pune diurnal sensor feed.');
      } else {
        const res = await api.simulateWeather({ preset: presetKey });
        setWeather(res.weather);
        setCustomTemp(res.weather.temperature_c);
        setCustomRain(res.weather.rainfall_mm);
        setCustomHumidity(res.weather.humidity_pct);
        setCustomWind(res.weather.wind_speed_kmh || 10);
        setFeedback(`Activated '${res.weather.preset_name || presetKey}' scenario.`);
      }
    } catch (err) {
      setFeedback(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Handle Live Slider Updates
  const handleApplyCustom = async (t, r, h, w) => {
    setLoading(true);
    try {
      const res = await api.simulateWeather({
        temperature_c: parseFloat(t ?? customTemp),
        rainfall_mm: parseFloat(r ?? customRain),
        humidity_pct: parseFloat(h ?? customHumidity),
        wind_speed_kmh: parseFloat(w ?? customWind),
      });
      setWeather(res.weather);
      setActivePreset('custom');
      setFeedback(`Live simulation: ${t ?? customTemp}°C, ${r ?? customRain}mm rain, ${h ?? customHumidity}% RH.`);
    } catch (err) {
      setFeedback(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Extract analysis fields with fallbacks
  const catAnalysis = weather.category_analysis || {
    cooked_meals: { name: 'Cooked Meals', spoilage_multiplier: 1.35, current_safe_hours: 2.9, status_label: 'Expedited Dispatch', risk_description: 'Rapid bacterial proliferation in danger zone (20°C - 60°C).', color: '#e11d48' },
    dairy: { name: 'Dairy & Milk', spoilage_multiplier: 1.25, current_safe_hours: 4.8, status_label: 'Expedited Dispatch', risk_description: 'Lactic acid fermentation and souring above 15°C.', color: '#d97706' },
    produce: { name: 'Fresh Produce', spoilage_multiplier: 1.15, current_safe_hours: 20.8, status_label: 'Stable Window', risk_description: 'Accelerated respiration and moisture loss.', color: '#16a34a' },
    bakery: { name: 'Bakery & Bread', spoilage_multiplier: 1.12, current_safe_hours: 16.0, status_label: 'Stable Window', risk_description: 'Moisture retrogradation and mold proliferation.', color: '#8b5cf6' },
    canned_goods: { name: 'Canned & Dry', spoilage_multiplier: 1.02, current_safe_hours: 70.5, status_label: 'Stable Window', risk_description: 'Hermetically stable packaging.', color: '#0284c7' },
  };

  const microZones = weather.micro_zones || [
    { zone_id: 'PUN_ZONE_01', name: 'Shivajinagar / Central Pune', risk_score: 55, risk_level: 'MODERATE', risk_color: '#d97706', transit_delay_pct: 15, waterlog_susceptibility: 'High (COEP / Underpass bottlenecks)', priority_focus: 'Local short-range dispatches under 3km' },
    { zone_id: 'PUN_ZONE_02', name: 'Hinjawadi IT Corridor', risk_score: 62, risk_level: 'MODERATE', risk_color: '#d97706', transit_delay_pct: 25, waterlog_susceptibility: 'Moderate (Highway congestion)', priority_focus: 'Insulated refrigerated vans' },
    { zone_id: 'PUN_ZONE_03', name: 'Hadapsar / Magarpatta', risk_score: 58, risk_level: 'MODERATE', risk_color: '#d97706', transit_delay_pct: 20, waterlog_susceptibility: 'Moderate (Solapur highway)', priority_focus: 'Rapid batch dispatches to East shelters' },
    { zone_id: 'PUN_ZONE_04', name: 'Kothrud / Paud Road', risk_score: 38, risk_level: 'LOW', risk_color: '#16a34a', transit_delay_pct: 5, waterlog_susceptibility: 'Low (Hill gradient drainage)', priority_focus: 'Rapid 2-wheeler / EV corridors' },
    { zone_id: 'PUN_ZONE_05', name: 'Viman Nagar / Kharadi', risk_score: 45, risk_level: 'MODERATE', risk_color: '#d97706', transit_delay_pct: 10, waterlog_susceptibility: 'Low to Moderate (Nagar Road)', priority_focus: 'Corporate cafeteria surplus aggregation' },
    { zone_id: 'PUN_ZONE_06', name: 'Swargate / Katraj Gateway', risk_score: 74, risk_level: 'HIGH', risk_color: '#e11d48', transit_delay_pct: 35, waterlog_susceptibility: 'High (Katraj tunnel & junction)', priority_focus: 'Weather-adaptive rerouting around choke points' },
  ];

  const fleetAdvisory = weather.fleet_advisory || {
    insulated_bags_mandatory: weather.temperature_c >= 30,
    ice_gel_packs_required: weather.temperature_c >= 34,
    refrigerated_van_required: weather.temperature_c >= 36 && weather.rainfall_mm > 10,
    max_recommended_radius_km: weather.temperature_c >= 36 ? 12.0 : 25.0,
    dispatch_priority: weather.temperature_c >= 30 ? 'High-Perishables First' : 'Balanced FIFO',
    summary: 'Standard ambient delivery bags suitable for current weather.',
  };

  const solverAdapt = weather.solver_adaptation || {
    urgency_weight_base: 5.0,
    urgency_weight_adjusted: (5.0 * (weather.spoilage_multiplier || 1.15)).toFixed(2),
    transit_cost_weight_base: 1.0,
    transit_cost_weight_adjusted: (1.0 * (weather.transit_delay_multiplier || 1.0)).toFixed(2),
    qaoa_hamiltonian_impact: `QAOA Hamiltonian parameterizes thermal decay penalties, prioritizing urgent cooked meals.`,
    classical_milp_impact: `Classical MILP scales urgency reward weights and transit friction for local clustering.`,
  };

  return (
    <div className="space-y-6 pb-12">
      {/* ── Top Hero Banner ── */}
      <div style={{
        background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #1e3a8a 100%)',
        borderRadius: 20, padding: '24px 28px', color: 'white',
        boxShadow: '0 12px 30px -8px rgba(15, 23, 42, 0.4)',
        border: '1px solid rgba(255,255,255,0.1)',
      }}>
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span style={{
                background: 'rgba(56, 189, 248, 0.2)', color: '#38bdf8',
                border: '1px solid rgba(56, 189, 248, 0.4)',
                fontSize: 11, fontWeight: 700, padding: '2px 9px', borderRadius: 99,
                textTransform: 'uppercase', letterSpacing: '0.06em',
                display: 'inline-flex', alignItems: 'center', gap: 5,
              }}>
                <Activity size={12} />
                Live Meteorological & Spoilage Intelligence
              </span>
              <span style={{
                background: weather.is_override ? 'rgba(234, 88, 12, 0.25)' : 'rgba(34, 197, 94, 0.25)',
                color: weather.is_override ? '#fdba74' : '#86efac',
                border: `1px solid ${weather.is_override ? 'rgba(234, 88, 12, 0.4)' : 'rgba(34, 197, 94, 0.4)'}`,
                fontSize: 11, fontWeight: 700, padding: '2px 9px', borderRadius: 99,
              }}>
                {weather.source_label || (weather.is_override ? 'Custom Simulation' : 'Live Diurnal Sensor')}
              </span>
            </div>

            <h1 className="text-2xl lg:text-3xl font-extrabold tracking-tight text-white m-0">
              Pune Dynamic Weather & Food Decay Analysis
            </h1>
            <p className="text-slate-300 text-sm mt-2 max-w-2xl leading-relaxed">
              Real-time atmospheric modeling for quantum-assisted food redistribution. Computes Arrhenius biological decay curves, monsoon road transit friction, Pune micro-zone vulnerability indices, and cold-chain fleet dispatch protocols.
            </p>
          </div>

          {/* Quick Solver Trigger Button */}
          <div className="flex items-center gap-3">
            <button
              onClick={() => onNavigate && onNavigate('solve')}
              style={{
                background: 'linear-gradient(135deg, #e8500a 0%, #ea580c 100%)',
                color: 'white', border: 'none', borderRadius: 12,
                padding: '12px 20px', fontSize: 13, fontWeight: 700,
                cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8,
                boxShadow: '0 4px 16px rgba(232, 80, 10, 0.45)',
                whiteSpace: 'nowrap',
              }}
            >
              <Play size={16} fill="white" />
              Run Weather-Aware Solvers
            </button>
          </div>
        </div>

        {/* Live Weather Metrics Strip */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mt-6 pt-6 border-t border-slate-700/60">
          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Ambient Temp</span>
              <Thermometer size={14} className="text-amber-400" />
            </div>
            <div className="text-2xl font-black text-white">{weather.temperature_c}°C</div>
            <div className="text-[11px] text-slate-400 mt-0.5">Feels like {weather.feels_like_c || weather.temperature_c}°C</div>
          </div>

          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Spoilage Speed</span>
              <Flame size={14} className={weather.spoilage_multiplier > 1.3 ? "text-rose-400" : "text-emerald-400"} />
            </div>
            <div className={`text-2xl font-black ${weather.spoilage_multiplier > 1.3 ? 'text-rose-400' : 'text-emerald-400'}`}>
              {weather.spoilage_multiplier}x
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">thermal decay rate</div>
          </div>

          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Rain & Transit</span>
              <CloudRain size={14} className="text-sky-400" />
            </div>
            <div className="text-2xl font-black text-sky-300">
              +{Math.round(((weather.transit_delay_multiplier || 1.0) - 1.0) * 100)}%
            </div>
            <div className="text-[11px] text-slate-400 mt-0.5">{weather.rainfall_mm}mm precipitation</div>
          </div>

          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Humidity</span>
              <Droplets size={14} className="text-teal-400" />
            </div>
            <div className="text-2xl font-black text-white">{weather.humidity_pct}%</div>
            <div className="text-[11px] text-slate-400 mt-0.5">relative moisture</div>
          </div>

          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Wind & Air</span>
              <Wind size={14} className="text-indigo-400" />
            </div>
            <div className="text-2xl font-black text-white">{weather.wind_speed_kmh || 10} km/h</div>
            <div className="text-[11px] text-slate-400 mt-0.5">{weather.pressure_hpa || 1012} hPa</div>
          </div>

          <div className="bg-slate-800/70 backdrop-blur rounded-xl p-3 border border-slate-700">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-1">
              <span>Risk Status</span>
              <ShieldCheck size={14} className="text-emerald-400" />
            </div>
            <div className="text-base font-black text-white leading-tight mt-1">
              <span style={{
                background: weather.badge_color || (weather.spoilage_multiplier >= 1.5 ? '#e11d48' : '#16a34a'),
                color: 'white', padding: '3px 8px', borderRadius: 6, fontSize: 11,
              }}>
                {weather.risk_level || 'OPTIMAL'}
              </span>
            </div>
            <div className="text-[11px] text-slate-400 mt-1.5 truncate">{weather.condition || 'Clear Sky'}</div>
          </div>
        </div>
      </div>

      {/* ── Sub-Navigation Tabs ── */}
      <div className="flex items-center gap-2 border-b border-gray-200 pb-2 overflow-x-auto">
        {[
          { id: 'overview', label: 'Overview & Simulation Workbench', icon: Sliders },
          { id: 'categories', label: 'Food Spoilage & Safe Countdowns', icon: Box },
          { id: 'microzones', label: 'Pune Micro-Zones Vulnerability', icon: MapPin },
          { id: 'batch_impact', label: 'Active Instance Batches', icon: Layers },
          { id: 'solvers', label: 'Quantum & Classical Calibration', icon: Atom },
        ].map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setAnalysisTab(id)}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl font-bold text-xs transition-all ${
              analysisTab === id
                ? 'bg-slate-900 text-white shadow-sm'
                : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Icon size={14} />
            <span>{label}</span>
          </button>
        ))}
      </div>

      {/* ── TAB 1: OVERVIEW & SIMULATION WORKBENCH ── */}
      {analysisTab === 'overview' && (
        <div className="space-y-6">
          {/* Simulation Controls Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Left 7 cols: Preset Scenario Cards */}
            <div className="lg:col-span-7 bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                    <Sparkles size={18} className="text-amber-500" />
                    Preset Weather Scenarios
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    1-click simulation of extreme climatic conditions to test solver adaptability
                  </p>
                </div>
                {weather.is_override && (
                  <button
                    onClick={() => handleApplyPreset('live')}
                    className="text-xs font-bold text-emerald-700 bg-emerald-50 hover:bg-emerald-100 px-3 py-1.5 rounded-lg border border-emerald-200 flex items-center gap-1.5"
                  >
                    <RotateCcw size={13} />
                    Reset to Live Feed
                  </button>
                )}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {/* Live Diurnal Feed */}
                <button
                  onClick={() => handleApplyPreset('live')}
                  disabled={loading}
                  className={`p-3.5 rounded-xl text-left border transition-all cursor-pointer ${
                    activePreset === 'live'
                      ? 'border-emerald-600 bg-emerald-50/70 shadow-sm'
                      : 'border-slate-200 hover:border-slate-300 bg-white'
                  }`}
                >
                  <div className="flex items-center gap-2 font-bold text-sm text-slate-900">
                    <Sun size={16} className="text-emerald-600" />
                    Live Pune Diurnal Sensor
                  </div>
                  <p className="text-xs text-slate-600 mt-1 line-clamp-2">
                    Real-time diurnal ambient cycle ({weather.temperature_c}°C). Nominal redistribution.
                  </p>
                  <div className="flex items-center gap-3 text-[11px] font-semibold text-emerald-700 mt-2">
                    <span>1.0x - 1.15x Decay</span>
                    <span>&bull;</span>
                    <span>0mm Rain</span>
                  </div>
                </button>

                {/* Summer Heatwave */}
                <button
                  onClick={() => handleApplyPreset('heatwave')}
                  disabled={loading}
                  className={`p-3.5 rounded-xl text-left border transition-all cursor-pointer ${
                    activePreset === 'heatwave'
                      ? 'border-rose-600 bg-rose-50/70 shadow-sm'
                      : 'border-slate-200 hover:border-slate-300 bg-white'
                  }`}
                >
                  <div className="flex items-center gap-2 font-bold text-sm text-slate-900">
                    <Flame size={16} className="text-rose-600" />
                    Summer Heatwave (38.5°C)
                  </div>
                  <p className="text-xs text-slate-600 mt-1 line-clamp-2">
                    Extreme solar thermal load. Safe cooked meal window drops to 1.5 hrs.
                  </p>
                  <div className="flex items-center gap-3 text-[11px] font-semibold text-rose-700 mt-2">
                    <span>2.1x Spoilage Multiplier</span>
                    <span>&bull;</span>
                    <span>Mandatory Cold-Chain</span>
                  </div>
                </button>

                {/* Monsoon Downpour */}
                <button
                  onClick={() => handleApplyPreset('monsoon')}
                  disabled={loading}
                  className={`p-3.5 rounded-xl text-left border transition-all cursor-pointer ${
                    activePreset === 'monsoon'
                      ? 'border-sky-600 bg-sky-50/70 shadow-sm'
                      : 'border-slate-200 hover:border-slate-300 bg-white'
                  }`}
                >
                  <div className="flex items-center gap-2 font-bold text-sm text-slate-900">
                    <CloudRain size={16} className="text-sky-600" />
                    Monsoon Cloudburst (28mm)
                  </div>
                  <p className="text-xs text-slate-600 mt-1 line-clamp-2">
                    Heavy waterlogging at Swargate and COEP. Transit friction jumps by +45%.
                  </p>
                  <div className="flex items-center gap-3 text-[11px] font-semibold text-sky-700 mt-2">
                    <span>+45% Rain Delay</span>
                    <span>&bull;</span>
                    <span>Tight Local Corridors</span>
                  </div>
                </button>

                {/* Humid Afternoon */}
                <button
                  onClick={() => handleApplyPreset('humid_warm')}
                  disabled={loading}
                  className={`p-3.5 rounded-xl text-left border transition-all cursor-pointer ${
                    activePreset === 'humid_warm'
                      ? 'border-amber-600 bg-amber-50/70 shadow-sm'
                      : 'border-slate-200 hover:border-slate-300 bg-white'
                  }`}
                >
                  <div className="flex items-center gap-2 font-bold text-sm text-slate-900">
                    <Droplets size={16} className="text-amber-600" />
                    Humid Afternoon (33°C, 75% RH)
                  </div>
                  <p className="text-xs text-slate-600 mt-1 line-clamp-2">
                    Compound moisture & heat accelerating dairy souring and bakery mold growth.
                  </p>
                  <div className="flex items-center gap-3 text-[11px] font-semibold text-amber-700 mt-2">
                    <span>1.75x Spoilage</span>
                    <span>&bull;</span>
                    <span>Accelerated FIFO</span>
                  </div>
                </button>
              </div>

              {/* Feedback toast */}
              {feedback && (
                <div className="flex items-center gap-2 p-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs font-semibold text-slate-700">
                  <Check size={14} className="text-emerald-600 shrink-0" />
                  <span>{feedback}</span>
                </div>
              )}
            </div>

            {/* Right 5 cols: Custom Sliders Workbench */}
            <div className="lg:col-span-5 bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
              <h3 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                <Sliders size={18} className="text-indigo-600" />
                Custom Parameter Calibration
              </h3>

              <div className="space-y-4">
                {/* Temperature Slider */}
                <div>
                  <div className="flex justify-between items-center text-xs font-bold text-slate-700 mb-1">
                    <span>Temperature</span>
                    <span className="text-amber-600 font-extrabold">{customTemp}°C</span>
                  </div>
                  <input
                    type="range"
                    min="15"
                    max="45"
                    step="0.5"
                    value={customTemp}
                    onChange={(e) => {
                      setCustomTemp(e.target.value);
                      handleApplyCustom(e.target.value, customRain, customHumidity, customWind);
                    }}
                    className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-amber-600"
                  />
                  <div className="flex justify-between text-[10px] text-slate-400 mt-0.5">
                    <span>15°C (Winter)</span>
                    <span>30°C (Warm)</span>
                    <span>45°C (Extreme)</span>
                  </div>
                </div>

                {/* Humidity Slider */}
                <div>
                  <div className="flex justify-between items-center text-xs font-bold text-slate-700 mb-1">
                    <span>Relative Humidity</span>
                    <span className="text-teal-600 font-extrabold">{customHumidity}%</span>
                  </div>
                  <input
                    type="range"
                    min="20"
                    max="100"
                    step="1"
                    value={customHumidity}
                    onChange={(e) => {
                      setCustomHumidity(e.target.value);
                      handleApplyCustom(customTemp, customRain, e.target.value, customWind);
                    }}
                    className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-teal-600"
                  />
                  <div className="flex justify-between text-[10px] text-slate-400 mt-0.5">
                    <span>20% (Dry)</span>
                    <span>60% (Nominal)</span>
                    <span>100% (Saturated)</span>
                  </div>
                </div>

                {/* Rainfall Slider */}
                <div>
                  <div className="flex justify-between items-center text-xs font-bold text-slate-700 mb-1">
                    <span>Precipitation (Rainfall)</span>
                    <span className="text-sky-600 font-extrabold">{customRain} mm/h</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="60"
                    step="1"
                    value={customRain}
                    onChange={(e) => {
                      setCustomRain(e.target.value);
                      handleApplyCustom(customTemp, e.target.value, customHumidity, customWind);
                    }}
                    className="w-full h-2 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-sky-600"
                  />
                  <div className="flex justify-between text-[10px] text-slate-400 mt-0.5">
                    <span>0 mm (Clear)</span>
                    <span>20 mm (Heavy)</span>
                    <span>60 mm (Downpour)</span>
                  </div>
                </div>
              </div>

              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-600">
                <strong>Live Advisory:</strong> {weather.advisory}
              </div>
            </div>
          </div>

          {/* 12-Hour Diurnal Forecast & Spoilage Timeline */}
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h3 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                  <Clock size={18} className="text-brand-600" />
                  12-Hour Diurnal Solar & Spoilage Forecast (Pune Grid)
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Hourly projection of ambient thermal curves and decay acceleration for predictive dispatch scheduling
                </p>
              </div>
              <div className="flex items-center gap-4 text-xs font-semibold">
                <span className="flex items-center gap-1.5 text-emerald-700"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> Optimal Window</span>
                <span className="flex items-center gap-1.5 text-amber-700"><span className="w-2.5 h-2.5 rounded-full bg-amber-500"></span> Warm Window</span>
                <span className="flex items-center gap-1.5 text-rose-700"><span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span> Critical Danger Zone</span>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-6 xl:grid-cols-12 gap-2.5 overflow-x-auto pt-2">
              {forecast.map((item, idx) => (
                <div
                  key={idx}
                  className={`p-3 rounded-xl border text-center transition-all ${
                    item.is_current
                      ? 'bg-slate-900 text-white border-slate-900 ring-2 ring-brand-500'
                      : item.risk_status === 'CRITICAL'
                        ? 'bg-rose-50/70 border-rose-200 text-slate-800'
                        : item.risk_status === 'ELEVATED'
                          ? 'bg-amber-50/70 border-amber-200 text-slate-800'
                          : 'bg-emerald-50/70 border-emerald-200 text-slate-800'
                  }`}
                >
                  <div className={`text-xs font-bold ${item.is_current ? 'text-brand-300' : 'text-slate-500'}`}>
                    {item.display_label}
                  </div>
                  <div className="text-base font-extrabold my-1">{item.temperature_c}°C</div>
                  <div className={`text-[11px] font-bold ${
                    item.is_current ? 'text-amber-300' : item.risk_color
                  }`}>
                    {item.spoilage_multiplier}x decay
                  </div>
                  <div className={`text-[10px] mt-1 pt-1 border-t ${
                    item.is_current ? 'border-slate-700 text-slate-300' : 'border-slate-200 text-slate-500'
                  }`}>
                    Safe: {item.cooked_meals_safe_hours}h
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 2: FOOD SPOILAGE & SAFE COUNTDOWNS ── */}
      {analysisTab === 'categories' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {Object.entries(catAnalysis).map(([catKey, cat]) => (
              <div
                key={catKey}
                className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="w-3.5 h-3.5 rounded-full shrink-0" style={{ background: cat.color || getCategoryColor(catKey) }} />
                      <h4 className="font-extrabold text-slate-900 text-base m-0">{cat.name}</h4>
                    </div>
                    <span style={{
                      fontSize: 11, fontWeight: 700,
                      background: cat.spoilage_multiplier >= 1.5 ? '#fee2e2' : '#f0fdf4',
                      color: cat.spoilage_multiplier >= 1.5 ? '#b91c1c' : '#15803d',
                      padding: '3px 8px', borderRadius: 99,
                    }}>
                      {cat.status_label || 'Active'}
                    </span>
                  </div>

                  <p className="text-xs text-slate-500 line-clamp-2">
                    {cat.description || cat.risk_description}
                  </p>

                  <div className="grid grid-cols-2 gap-2.5 my-4 bg-slate-50 p-3 rounded-xl border border-slate-100">
                    <div>
                      <span className="text-[11px] text-slate-400 block">Current Safe Window</span>
                      <span className="text-xl font-extrabold text-slate-900">{cat.current_safe_hours} hrs</span>
                      <span className="text-[10px] text-slate-500 block">({cat.current_safe_minutes || Math.round(cat.current_safe_hours * 60)} mins)</span>
                    </div>
                    <div>
                      <span className="text-[11px] text-slate-400 block">Spoilage Multiplier</span>
                      <span className={`text-xl font-extrabold ${cat.spoilage_multiplier > 1.25 ? 'text-rose-600' : 'text-emerald-600'}`}>
                        {cat.spoilage_multiplier}x
                      </span>
                      <span className="text-[10px] text-slate-500 block">decay speedup</span>
                    </div>
                  </div>

                  <div className="text-xs text-slate-600 space-y-1.5">
                    <div><strong>Nominal Safe Limit:</strong> {cat.nominal_safe_hours || 4.0} hours (at 24°C)</div>
                    <div><strong>Biological Pathology:</strong> {cat.risk_description}</div>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold">
                  <span className="text-slate-500">Dispatch SLA:</span>
                  <span className={cat.current_safe_hours < 2.5 ? "text-rose-600 font-bold" : "text-slate-700"}>
                    {cat.current_safe_hours < 2.5 ? "🚨 High Urgent Priority" : "Standard Route Batch"}
                  </span>
                </div>
              </div>
            ))}
          </div>

          {/* Cold-Chain Fleet Advisory Protocol Card */}
          <div className="bg-gradient-to-r from-blue-950 to-indigo-900 rounded-2xl p-6 text-white shadow-sm border border-blue-800">
            <h3 className="font-extrabold text-base flex items-center gap-2 mb-3">
              <Truck size={18} className="text-sky-400" />
              Fleet Cold-Chain & Packaging Protocols
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-white/10 backdrop-blur rounded-xl p-3 border border-white/15">
                <span className="text-xs text-slate-300 block">Insulated Bags Status</span>
                <span className="text-sm font-bold text-white mt-1 block">
                  {fleetAdvisory.insulated_bags_mandatory ? '🔴 Mandatory for All Perishables' : '🟢 Standard Food Bags Suitable'}
                </span>
              </div>
              <div className="bg-white/10 backdrop-blur rounded-xl p-3 border border-white/15">
                <span className="text-xs text-slate-300 block">Ice Gel Packs</span>
                <span className="text-sm font-bold text-white mt-1 block">
                  {fleetAdvisory.ice_gel_packs_required ? '❄️ Active (Thermal Barrier)' : 'Not Required (Normal Temp)'}
                </span>
              </div>
              <div className="bg-white/10 backdrop-blur rounded-xl p-3 border border-white/15">
                <span className="text-xs text-slate-300 block">Max Recommended Radius</span>
                <span className="text-sm font-bold text-white mt-1 block">
                  {fleetAdvisory.max_recommended_radius_km} km max delivery radius
                </span>
              </div>
              <div className="bg-white/10 backdrop-blur rounded-xl p-3 border border-white/15">
                <span className="text-xs text-slate-300 block">Redistribution Priority</span>
                <span className="text-sm font-bold text-white mt-1 block">
                  {fleetAdvisory.dispatch_priority}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 3: PUNE MICRO-ZONES VULNERABILITY ── */}
      {analysisTab === 'microzones' && (
        <div className="space-y-6">
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm">
            <h3 className="font-extrabold text-slate-900 text-base mb-1 flex items-center gap-2">
              <MapPin size={18} className="text-forest-600" />
              Pune Metropolitan Micro-Zone Logistics Vulnerability Matrix
            </h3>
            <p className="text-xs text-slate-500 mb-6">
              Micro-climate transit friction, underpass waterlogging bottlenecks, and priority dispatch recommendations across Pune's 6 operational zones
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {microZones.map((zone) => (
                <div
                  key={zone.zone_id}
                  className="p-5 rounded-2xl border border-slate-200 bg-slate-50/50 hover:bg-white transition-all shadow-sm space-y-3"
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">{zone.zone_id}</span>
                      <h4 className="font-extrabold text-slate-900 text-base">{zone.name}</h4>
                    </div>
                    <span style={{
                      background: zone.risk_color,
                      color: 'white', fontSize: 11, fontWeight: 700,
                      padding: '3px 9px', borderRadius: 99,
                    }}>
                      {zone.risk_level} RISK
                    </span>
                  </div>

                  <p className="text-xs text-slate-600 font-medium">
                    {zone.role}
                  </p>

                  <div className="space-y-2 pt-2 border-t border-slate-200 text-xs">
                    <div className="flex justify-between items-center">
                      <span className="text-slate-500">Vulnerability Score:</span>
                      <strong className="text-slate-900">{zone.risk_score} / 100</strong>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-slate-500">Transit Delay Penalty:</span>
                      <strong className={zone.transit_delay_pct > 20 ? "text-rose-600" : "text-slate-800"}>
                        +{zone.transit_delay_pct}% delay
                      </strong>
                    </div>
                    <div className="text-slate-600">
                      <strong>Waterlog Bottlenecks:</strong> {zone.waterlog_susceptibility}
                    </div>
                    <div className="text-slate-700 bg-white p-2 rounded-lg border border-slate-200 mt-2">
                      <strong>Priority Strategy:</strong> {zone.priority_focus}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 4: ACTIVE INSTANCE BATCHES ── */}
      {analysisTab === 'batch_impact' && (
        <div className="space-y-6">
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h3 className="font-extrabold text-slate-900 text-base flex items-center gap-2">
                  <Layers size={18} className="text-brand-600" />
                  Active Food Batches Weather Vulnerability
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Batch-by-batch decay acceleration for active redistribution instance ({instanceImpact?.summary?.total_sources || puneSources.length} sources)
                </p>
              </div>
              <button
                onClick={loadInstanceImpact}
                className="text-xs font-bold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg flex items-center gap-1.5 shrink-0"
              >
                <RotateCcw size={13} />
                Recalculate Batches
              </button>
            </div>

            {/* Impact Summary Strip */}
            {instanceImpact?.summary && (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-slate-50 p-4 rounded-xl border border-slate-200">
                <div>
                  <span className="text-xs text-slate-500 block">Total Surplus At Risk</span>
                  <span className="text-xl font-extrabold text-slate-900">{instanceImpact.summary.total_kg} kg</span>
                  <span className="text-[11px] text-slate-400 block">{instanceImpact.summary.total_sources} donor batches</span>
                </div>
                <div>
                  <span className="text-xs text-slate-500 block">Critical Batches (&lt; 2 hrs)</span>
                  <span className="text-xl font-extrabold text-rose-600">{instanceImpact.summary.critical_batches_count} batches</span>
                  <span className="text-[11px] text-rose-500 block">{instanceImpact.summary.critical_kg} kg emergency</span>
                </div>
                <div>
                  <span className="text-xs text-slate-500 block">Cold-Chain Required</span>
                  <span className="text-xl font-extrabold text-sky-600">{instanceImpact.summary.cold_chain_required_count} batches</span>
                  <span className="text-[11px] text-slate-400 block">insulated fleet vans</span>
                </div>
                <div>
                  <span className="text-xs text-slate-500 block">Potential Meals Saved</span>
                  <span className="text-xl font-extrabold text-emerald-600">{instanceImpact.summary.total_meals_at_risk} meals</span>
                  <span className="text-[11px] text-emerald-600 block">{instanceImpact.summary.total_co2_at_risk_kg} kg CO2e averted</span>
                </div>
              </div>
            )}

            {/* Batch Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 font-bold bg-slate-50">
                    <th className="p-3">Donor / Source</th>
                    <th className="p-3">Category</th>
                    <th className="p-3">Quantity</th>
                    <th className="p-3">Original Expiry</th>
                    <th className="p-3">Weather-Adjusted Safe Window</th>
                    <th className="p-3">Decay Multiplier</th>
                    <th className="p-3">Packaging Advisory</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(instanceImpact?.batch_impacts || []).map((batch, i) => (
                    <tr key={i} className="hover:bg-slate-50/80 transition-colors">
                      <td className="p-3 font-bold text-slate-900">
                        {batch.donor_name}
                        <span className="block text-[11px] font-normal text-slate-400">{batch.locality}</span>
                      </td>
                      <td className="p-3">
                        <span className="flex items-center gap-1.5 font-semibold text-slate-700">
                          <span className="w-2.5 h-2.5 rounded-full" style={{ background: getCategoryColor(batch.category) }} />
                          {batch.category_name}
                        </span>
                      </td>
                      <td className="p-3 font-extrabold text-slate-800">{batch.quantity_kg} kg</td>
                      <td className="p-3 text-slate-600">{batch.original_expiry_hours} hrs</td>
                      <td className="p-3 font-extrabold text-slate-900">
                        <span className={batch.adjusted_safe_hours < 2.0 ? 'text-rose-600 font-black' : 'text-slate-800'}>
                          {batch.adjusted_safe_hours} hrs
                        </span>
                        <span className="block text-[10px] text-slate-400">({batch.adjusted_safe_minutes} mins)</span>
                      </td>
                      <td className="p-3">
                        <span className={`font-bold ${batch.batch_spoilage_multiplier > 1.2 ? 'text-rose-600' : 'text-emerald-600'}`}>
                          {batch.batch_spoilage_multiplier}x
                        </span>
                      </td>
                      <td className="p-3 text-slate-600 text-[11px]">
                        {batch.packaging_recommendation}
                      </td>
                      <td className="p-3">
                        <span style={{
                          background: batch.urgency_color, color: 'white',
                          padding: '3px 8px', borderRadius: 99, fontSize: 10, fontWeight: 700,
                        }}>
                          {batch.urgency_label}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ── TAB 5: QUANTUM & CLASSICAL SOLVER CALIBRATION ── */}
      {analysisTab === 'solvers' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* QAOA Hamiltonian Card */}
            <div className="bg-white rounded-2xl p-6 border-2 border-purple-200 shadow-sm space-y-4">
              <div className="flex items-center gap-2 text-purple-800 font-extrabold text-base">
                <Atom size={20} className="text-purple-600" />
                Quantum QAOA Cost Hamiltonian Formulation
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                QAOA reformulates food redistribution as a binary QUBO Ising cost Hamiltonian <span className="font-mono text-purple-700 font-bold">H_C</span> mapped to Pauli-Z qubit operators:
              </p>

              <div className="bg-purple-50 p-4 rounded-xl font-mono text-xs text-purple-900 border border-purple-100 space-y-2">
                <div>H_C = - &sum; [w_urgency(weather) &middot; u_i &middot; p_j] Z_ij + &sum; [w_cost(rain) &middot; d_ij] Z_ij + &lambda; &middot; Penalty</div>
                <div className="text-[11px] text-purple-700 font-sans mt-2">
                  Under ambient temperature <strong>{weather.temperature_c}°C</strong>, urgency weight scales from base <span className="font-bold">5.0</span> to <span className="font-bold">{solverAdapt.urgency_weight_adjusted}</span>.
                </div>
              </div>

              <div className="text-xs text-slate-700 space-y-2">
                <p><strong>Physical Meaning:</strong> QAOA parameterized quantum state evolution <span className="font-mono">|&gamma;, &beta;&rang;</span> constructively interferes optimal assignment configurations that deliver perishable meals to closest NGOs before thermal decay thresholds are crossed.</p>
              </div>
            </div>

            {/* Classical MILP Card */}
            <div className="bg-white rounded-2xl p-6 border-2 border-green-200 shadow-sm space-y-4">
              <div className="flex items-center gap-2 text-green-800 font-extrabold text-base">
                <Cpu size={20} className="text-green-600" />
                Classical Mixed-Integer Linear Program (MILP)
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Classical ILP solver (PuLP + CBC) maximizes net social benefit across continuous kg batch splits with dynamic environmental constraints:
              </p>

              <div className="bg-green-50 p-4 rounded-xl font-mono text-xs text-green-900 border border-green-100 space-y-2">
                <div>Maximize: w_demand &middot; &sum; x_ij + {solverAdapt.urgency_weight_adjusted} &middot; &sum; (u_i &middot; x_ij) - {solverAdapt.transit_cost_weight_adjusted} &middot; &sum; (c_ij &middot; x_ij)</div>
                <div className="text-[11px] text-green-700 font-sans mt-2">
                  Rain friction factor: <strong>{solverAdapt.transit_cost_weight_adjusted}x</strong> distance cost penalty.
                </div>
              </div>

              <div className="text-xs text-slate-700 space-y-2">
                <p><strong>Operational Impact:</strong> When rain or heat surges, the classical optimizer tightens the spatial radius to minimize perishable travel time across Pune choke points.</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
