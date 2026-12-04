import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import {
  Sun, CloudRain, Thermometer, Wind, AlertTriangle,
  RotateCcw, Sparkles, Check, X, Flame, ShieldAlert,
  Droplets, Sliders, Box, MapPin, ArrowRight,
} from 'lucide-react';
import { getCategoryColor } from '../utils/colors';

export default function WeatherWidget({ onClose, onNavigate }) {
  const { weather, setWeather, refreshWeather } = useApp();
  const [modalTab, setModalTab] = useState('presets');
  const [activePreset, setActivePreset] = useState(weather.preset || 'live');
  const [customTemp, setCustomTemp] = useState(weather.temperature_c || 28);
  const [customRain, setCustomRain] = useState(weather.rainfall_mm || 0);
  const [customHumidity, setCustomHumidity] = useState(weather.humidity_pct || 55);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState('');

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
        setFeedback('Weather reset; check source label for observed or synthetic fallback data.');
      } else {
        const res = await api.simulateWeather({ preset: presetKey });
        setWeather(res.weather);
        setCustomTemp(res.weather.temperature_c);
        setCustomRain(res.weather.rainfall_mm);
        setCustomHumidity(res.weather.humidity_pct);
        setFeedback(`Activated '${res.weather.preset_name || presetKey}' scenario.`);
      }
    } catch (err) {
      setFeedback(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleApplyCustom = async () => {
    setLoading(true);
    try {
      const res = await api.simulateWeather({
        temperature_c: parseFloat(customTemp),
        rainfall_mm: parseFloat(customRain),
        humidity_pct: parseFloat(customHumidity),
      });
      setWeather(res.weather);
      setActivePreset('custom');
      setFeedback(`Custom weather active: ${customTemp}°C, ${customRain}mm rain.`);
    } catch (err) {
      setFeedback(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const catAnalysis = weather.category_analysis || {};
  const microZones = weather.micro_zones || [];

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 1000,
      background: 'rgba(15, 23, 42, 0.65)',
      backdropFilter: 'blur(6px)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      padding: 16,
    }}>
      <div style={{
        background: 'white',
        borderRadius: 20,
        width: '100%', maxWidth: 620,
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
        border: '1px solid #e2e8f0',
        overflow: 'hidden',
      }}>
        {/* Header */}
        <div style={{
          padding: '18px 24px',
          borderBottom: '1px solid #f1f5f9',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          background: '#fafaf9',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{
              width: 36, height: 36, borderRadius: 10,
              background: '#e0f2fe', color: '#0369a1',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}>
              <Thermometer size={20} />
            </div>
            <div>
              <h2 style={{ fontSize: 16, fontWeight: 800, color: '#0f172a', margin: 0 }}>
                Weather & Spoilage Intelligence
              </h2>
              <p style={{ fontSize: 12, color: '#64748b', margin: '2px 0 0 0' }}>
                Thermal decay modeling & monsoon road transit friction calibration
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            style={{
              background: '#f1f5f9', border: 'none', borderRadius: '50%',
              width: 32, height: 32, display: 'flex', alignItems: 'center',
              justifyContent: 'center', cursor: 'pointer', color: '#64748b',
            }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Modal Navigation Tabs */}
        <div style={{
          display: 'flex', gap: 8, padding: '10px 24px 0 24px',
          borderBottom: '1px solid #f1f5f9', background: '#fafaf9',
        }}>
          {[
            { id: 'presets', label: 'Simulate Scenarios', icon: Sliders },
            { id: 'categories', label: 'Perishable Decays', icon: Box },
            { id: 'microzones', label: 'Pune Micro-Zones', icon: MapPin },
          ].map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setModalTab(id)}
              style={{
                display: 'flex', alignItems: 'center', gap: 6,
                padding: '6px 14px', borderRadius: '8px 8px 0 0',
                border: 'none',
                background: modalTab === id ? 'white' : 'transparent',
                color: modalTab === id ? '#0f172a' : '#64748b',
                fontWeight: modalTab === id ? 700 : 500,
                fontSize: 12, cursor: 'pointer',
                borderBottom: modalTab === id ? '2px solid #0f172a' : '2px solid transparent',
              }}
            >
              <Icon size={14} />
              <span>{label}</span>
            </button>
          ))}
        </div>

        <div style={{ padding: '20px 24px', maxHeight: '65vh', overflowY: 'auto' }}>
          {/* Active Weather Metrics Banner */}
          <div style={{
            background: weather.spoilage_multiplier >= 1.5 ? '#fff1f2' : '#f0fdf4',
            border: `1px solid ${weather.spoilage_multiplier >= 1.5 ? '#fecdd3' : '#bbf7d0'}`,
            borderRadius: 14, padding: '14px 18px',
            marginBottom: 16,
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                {weather.temperature_c >= 33 ? (
                  <Flame size={18} className="text-rose-600" />
                ) : weather.rainfall_mm > 10 ? (
                  <CloudRain size={18} className="text-sky-600" />
                ) : (
                  <Sun size={18} className="text-amber-600" />
                )}
                <span style={{ fontWeight: 700, fontSize: 14, color: '#0f172a' }}>
                  Pune Live: {weather.temperature_c}°C
                </span>
                <span style={{ fontSize: 12, color: '#64748b' }}>
                  ({weather.condition || 'Clear'})
                </span>
              </div>
              <span style={{
                fontSize: 10, fontWeight: 700,
                background: weather.spoilage_multiplier >= 1.5 ? '#e11d48' : '#16a34a',
                color: 'white', padding: '2px 8px', borderRadius: 99,
              }}>
                {weather.risk_level || 'OPTIMAL'}
              </span>
            </div>

            {/* Metrics Row */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8 }}>
              <div style={{ background: 'white', padding: '8px 10px', borderRadius: 8, border: '1px solid rgba(0,0,0,0.06)' }}>
                <span style={{ fontSize: 10, color: '#64748b', display: 'block' }}>Thermal Decay Rate</span>
                <span style={{ fontSize: 14, fontWeight: 800, color: weather.spoilage_multiplier > 1.2 ? '#e11d48' : '#16a34a' }}>
                  {weather.spoilage_multiplier}x
                </span>
              </div>

              <div style={{ background: 'white', padding: '8px 10px', borderRadius: 8, border: '1px solid rgba(0,0,0,0.06)' }}>
                <span style={{ fontSize: 10, color: '#64748b', display: 'block' }}>Monsoon Transit Delay</span>
                <span style={{ fontSize: 14, fontWeight: 800, color: weather.transit_delay_multiplier > 1.1 ? '#d97706' : '#0284c7' }}>
                  +{Math.round(((weather.transit_delay_multiplier || 1.0) - 1.0) * 100)}%
                </span>
              </div>

              <div style={{ background: 'white', padding: '8px 10px', borderRadius: 8, border: '1px solid rgba(0,0,0,0.06)' }}>
                <span style={{ fontSize: 10, color: '#64748b', display: 'block' }}>Humidity / Rain</span>
                <span style={{ fontSize: 14, fontWeight: 800, color: '#334155' }}>
                  {weather.humidity_pct}% / {weather.rainfall_mm}mm
                </span>
              </div>
            </div>
          </div>

          {/* TAB 1: PRESETS */}
          {modalTab === 'presets' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 10 }}>
                <button
                  onClick={() => handleApplyPreset('live')}
                  disabled={loading}
                  style={{
                    padding: '12px', borderRadius: 10,
                    border: `1.5px solid ${activePreset === 'live' ? '#1a6b3c' : '#e2e8f0'}`,
                    background: activePreset === 'live' ? '#f0fdf4' : 'white',
                    textAlign: 'left', cursor: 'pointer',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontWeight: 700, fontSize: 13, color: '#0f172a' }}>
                    <Sun size={15} className="text-emerald-600" />
                    Live Diurnal Feed
                  </div>
                  <span style={{ fontSize: 11, color: '#64748b', display: 'block', marginTop: 3 }}>
                    Nominal redistribution schedules
                  </span>
                </button>

                <button
                  onClick={() => handleApplyPreset('heatwave')}
                  disabled={loading}
                  style={{
                    padding: '12px', borderRadius: 10,
                    border: `1.5px solid ${activePreset === 'heatwave' ? '#e11d48' : '#e2e8f0'}`,
                    background: activePreset === 'heatwave' ? '#fff1f2' : 'white',
                    textAlign: 'left', cursor: 'pointer',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontWeight: 700, fontSize: 13, color: '#0f172a' }}>
                    <Flame size={15} className="text-rose-600" />
                    Heatwave (38.5°C)
                  </div>
                  <span style={{ fontSize: 11, color: '#64748b', display: 'block', marginTop: 3 }}>
                    2.1x spoilage rate. Urgent QAOA routing.
                  </span>
                </button>

                <button
                  onClick={() => handleApplyPreset('monsoon')}
                  disabled={loading}
                  style={{
                    padding: '12px', borderRadius: 10,
                    border: `1.5px solid ${activePreset === 'monsoon' ? '#0284c7' : '#e2e8f0'}`,
                    background: activePreset === 'monsoon' ? '#f0f9ff' : 'white',
                    textAlign: 'left', cursor: 'pointer',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontWeight: 700, fontSize: 13, color: '#0f172a' }}>
                    <CloudRain size={15} className="text-sky-600" />
                    Monsoon (28mm Rain)
                  </div>
                  <span style={{ fontSize: 11, color: '#64748b', display: 'block', marginTop: 3 }}>
                    +45% road transit friction penalty.
                  </span>
                </button>

                <button
                  onClick={() => handleApplyPreset('humid_warm')}
                  disabled={loading}
                  style={{
                    padding: '12px', borderRadius: 10,
                    border: `1.5px solid ${activePreset === 'humid_warm' ? '#d97706' : '#e2e8f0'}`,
                    background: activePreset === 'humid_warm' ? '#fffbeb' : 'white',
                    textAlign: 'left', cursor: 'pointer',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontWeight: 700, fontSize: 13, color: '#0f172a' }}>
                    <Droplets size={15} className="text-amber-600" />
                    Humid Warm (33°C)
                  </div>
                  <span style={{ fontSize: 11, color: '#64748b', display: 'block', marginTop: 3 }}>
                    1.75x accelerated perishable FIFO.
                  </span>
                </button>
              </div>

              {/* Sliders in widget */}
              <div style={{ background: '#f8fafc', padding: 14, borderRadius: 12, border: '1px solid #e2e8f0' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, fontWeight: 700, color: '#334155', marginBottom: 4 }}>
                  <span>Custom Temp: {customTemp}°C</span>
                  <span>Rain: {customRain} mm</span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                  <input
                    type="range" min="15" max="45" step="0.5"
                    value={customTemp}
                    onChange={(e) => setCustomTemp(e.target.value)}
                    className="accent-amber-600"
                  />
                  <input
                    type="range" min="0" max="50" step="1"
                    value={customRain}
                    onChange={(e) => setCustomRain(e.target.value)}
                    className="accent-sky-600"
                  />
                </div>
                <button
                  onClick={handleApplyCustom}
                  disabled={loading}
                  style={{
                    width: '100%', marginTop: 10, padding: '8px',
                    borderRadius: 8, background: '#0f172a', color: 'white',
                    border: 'none', fontSize: 12, fontWeight: 700, cursor: 'pointer',
                  }}
                >
                  Apply Custom Values
                </button>
              </div>
            </div>
          )}

          {/* TAB 2: CATEGORY DECAYS */}
          {modalTab === 'categories' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {Object.entries(catAnalysis).map(([catKey, cat]) => (
                <div
                  key={catKey}
                  style={{
                    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                    padding: '10px 14px', background: '#f8fafc', borderRadius: 10,
                    border: '1px solid #e2e8f0',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span style={{ width: 10, height: 10, borderRadius: '50%', background: cat.color || getCategoryColor(catKey) }} />
                    <div>
                      <strong style={{ fontSize: 13, color: '#0f172a', display: 'block' }}>{cat.name}</strong>
                      <span style={{ fontSize: 11, color: '#64748b' }}>Nominal: {cat.nominal_safe_hours || 4}h</span>
                    </div>
                  </div>

                  <div style={{ textAlign: 'right' }}>
                    <span style={{
                      fontSize: 13, fontWeight: 800,
                      color: cat.current_safe_hours < 2.5 ? '#e11d48' : '#16a34a',
                    }}>
                      {cat.current_safe_hours} hrs safe
                    </span>
                    <span style={{ fontSize: 11, color: '#94a3b8', display: 'block' }}>
                      ({cat.spoilage_multiplier}x decay)
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* TAB 3: MICRO-ZONES */}
          {modalTab === 'microzones' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {microZones.map((z) => (
                <div
                  key={z.zone_id}
                  style={{
                    padding: '10px 14px', background: '#f8fafc', borderRadius: 10,
                    border: '1px solid #e2e8f0',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <strong style={{ fontSize: 13, color: '#0f172a' }}>{z.name}</strong>
                    <span style={{
                      background: z.risk_color, color: 'white',
                      fontSize: 10, fontWeight: 700, padding: '2px 7px', borderRadius: 99,
                    }}>
                      {z.risk_level}
                    </span>
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#64748b', marginTop: 4 }}>
                    <span>Vulnerability: {z.risk_score}/100</span>
                    <span>Transit delay: +{z.transit_delay_pct}%</span>
                  </div>
                  <span style={{ fontSize: 11, color: '#475569', display: 'block', marginTop: 3 }}>
                    {z.waterlog_susceptibility}
                  </span>
                </div>
              ))}
            </div>
          )}

          {feedback && (
            <div style={{
              marginTop: 14, padding: '8px 12px', borderRadius: 8,
              background: '#f8fafc', border: '1px solid #e2e8f0',
              fontSize: 12, color: '#334155', fontWeight: 600,
              display: 'flex', alignItems: 'center', gap: 6,
            }}>
              <Check size={14} className="text-emerald-600" />
              {feedback}
            </div>
          )}
        </div>

        {/* Footer with Deep Intelligence Link */}
        <div style={{
          padding: '12px 24px',
          background: '#fafaf9',
          borderTop: '1px solid #f1f5f9',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        }}>
          {onNavigate && (
            <button
              onClick={() => {
                onClose();
                onNavigate('weather');
              }}
              style={{
                background: 'transparent', border: 'none', color: '#0284c7',
                fontSize: 12, fontWeight: 700, cursor: 'pointer',
                display: 'flex', alignItems: 'center', gap: 4,
              }}
            >
              Open Full Weather Screen <ArrowRight size={14} />
            </button>
          )}

          <button
            onClick={onClose}
            style={{
              background: '#1e293b', color: 'white', border: 'none',
              borderRadius: 8, padding: '8px 18px', fontSize: 13,
              fontWeight: 700, cursor: 'pointer', marginLeft: 'auto',
            }}
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
