import { useState, useEffect, useCallback } from 'react';
import { AppProvider, useApp } from './context/AppContext';
import LoginScreen from './screens/LoginScreen';
import SetupScreen from './screens/SetupScreen';
import SolveScreen from './screens/SolveScreen';
import BenchmarkScreen from './screens/BenchmarkScreen';
import AdminPortalScreen from './screens/AdminPortalScreen';
import UserPortalScreen from './screens/UserPortalScreen';
import SupplierPortalScreen from './screens/SupplierPortalScreen';
import WeatherAnalysisScreen from './screens/WeatherAnalysisScreen';
import WeatherWidget from './components/WeatherWidget';
import {
  Play, Layers, BarChart2, Zap, CheckCircle, CircleDot,
  ShieldCheck, HeartHandshake, Thermometer, Sun, CloudRain,
  Flame, MapPin, Building2, UserCheck, ArrowRightLeft, Activity,
  Utensils, Store, LogOut,
} from 'lucide-react';
import { api } from './utils/api';

/* ── SproutQ wordmark / logo SVG ──────────────────────────────── */
function Logo() {
  return (
    <div className="flex items-center gap-3">
      <div style={{
        width: 38, height: 38,
        background: 'linear-gradient(135deg, #1a6b3c 0%, #e8500a 100%)',
        borderRadius: 10,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        flexShrink: 0,
      }}>
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none"
          stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 22V12" />
          <path d="M5 12C5 7.029 9 3 14 3c0 5-4 9-9 9z" fill="white" stroke="none" />
          <circle cx="17" cy="10" r="1.5" fill="white" stroke="none"/>
          <circle cx="17" cy="14" r="1.5" fill="white" stroke="none"/>
          <line x1="14" y1="10" x2="15.5" y2="10" stroke="white" strokeWidth="1.5"/>
          <line x1="14" y1="14" x2="15.5" y2="14" stroke="white" strokeWidth="1.5"/>
        </svg>
      </div>
      <div>
        <div style={{
          fontFamily: "'Plus Jakarta Sans', sans-serif",
          fontWeight: 800,
          fontSize: 18,
          color: '#1e293b',
          letterSpacing: '-0.04em',
          lineHeight: 1.1,
        }}>
          SproutQ
        </div>
        <div style={{ fontSize: 11, color: '#94a3b8', fontWeight: 500, letterSpacing: '0.01em' }}>
          Quantum Food Redistribution &bull; Pune
        </div>
      </div>
    </div>
  );
}

function Shell() {
  const {
    user, isLoggedIn, logoutUser,
    weather, showWeatherModal, setShowWeatherModal,
    instance, setInstance, setInstanceId,
    setClassicalResult, setQuantumResult,
    setLoadingGenerate, setLoadingClassical, setLoadingQuantum,
    setQuantumPhase, nSources, setNSources, nNgos, setNNgos,
    classicalResult, quantumResult, resetAll,
  } = useApp();

  const [tab, setTab] = useState(
    user?.role === 'vendor' ? 'supplier_portal' :
    user?.role === 'user' ? 'user_portal' : 'admin_portal'
  );
  const [demoRunning, setDemoRunning] = useState(false);

  // Sync default tab if user role changes
  useEffect(() => {
    if (user?.role === 'vendor' && tab === 'user_portal') {
      setTab('supplier_portal');
    } else if (user?.role === 'ngo' && tab === 'user_portal') {
      setTab('admin_portal');
    }
  }, [user?.role, tab]);

  const runFullDemo = useCallback(async () => {
    setDemoRunning(true);
    resetAll();
    setNSources(4);
    setNNgos(4);
    setLoadingGenerate(true);
    let data;
    try {
      data = await api.generateInstance(4, 4, 42, 'pune');
      setInstance(data);
      setInstanceId(data.instance_id);
      setTab('setup');
    } catch {
      setDemoRunning(false);
      setLoadingGenerate(false);
      return;
    }
    setLoadingGenerate(false);
    await new Promise(r => setTimeout(r, 800));
    setTab('solve');
    setLoadingClassical(true);
    try {
      const cl = await api.solveClassical(data.instance_id, weather);
      setClassicalResult(cl);
    } catch { /* ignore */ }
    setLoadingClassical(false);
    await new Promise(r => setTimeout(r, 600));

    const PHASES = [
      'Building QUBO formulation…',
      'Encoding into quantum circuit…',
      'Running QAOA optimisation loop…',
      'Sampling optimal assignment…',
      'Decoding quantum measurement…',
    ];
    setLoadingQuantum(true);
    setQuantumPhase(PHASES[0]);
    let pi = 0;
    const phaseInterval = setInterval(() => {
      pi++;
      if (pi < PHASES.length) setQuantumPhase(PHASES[pi]);
      else clearInterval(phaseInterval);
    }, 1400);
    try {
      const qm = await api.solveQuantum(data.instance_id, 2, weather);
      clearInterval(phaseInterval);
      setQuantumResult(qm);
    } catch { clearInterval(phaseInterval); }
    setLoadingQuantum(false);
    setQuantumPhase('');
    await new Promise(r => setTimeout(r, 600));
    setTab('benchmark');
    setDemoRunning(false);
  }, [resetAll, setNSources, setNNgos, setLoadingGenerate, setInstance, setInstanceId,
      setLoadingClassical, setClassicalResult, setLoadingQuantum, setQuantumResult,
      setQuantumPhase, weather]);

  // Tab definitions for NGO vs Food Vendor
  const ngoTabs = [
    { id: 'admin_portal',    label: 'NGO Network Hub',         icon: ShieldCheck },
    { id: 'supplier_portal', label: 'Food Vendors & Surplus',  icon: Utensils },
    { id: 'weather',         label: 'Weather & Spoilage AI',   icon: Activity },
    { id: 'setup',           label: 'Scenario Setup',          icon: Layers },
    { id: 'solve',           label: 'Quantum Solver',          icon: CircleDot },
    { id: 'benchmark',       label: 'Benchmarks',              icon: BarChart2 },
  ];

  const vendorTabs = [
    { id: 'supplier_portal', label: 'Food Vendor Portal',      icon: Store },
    { id: 'admin_portal',    label: 'NGO Network Directory',   icon: ShieldCheck },
    { id: 'weather',         label: 'Weather & Spoilage AI',   icon: Activity },
    { id: 'setup',           label: 'Redistribution Setup',    icon: Layers },
    { id: 'solve',           label: 'Quantum Solver',          icon: CircleDot },
  ];

  const userTabs = [
    { id: 'user_portal',     label: 'Request Food & Relief Map', icon: HeartHandshake },
    { id: 'supplier_portal', label: 'Food Vendors & Surplus',    icon: Utensils },
    { id: 'weather',         label: 'Weather & Spoilage AI',     icon: Activity },
    { id: 'setup',           label: 'Redistribution Explorer',   icon: Layers },
    { id: 'solve',           label: 'Quantum Solver',            icon: CircleDot },
  ];

  if (!isLoggedIn || !user) {
    return <LoginScreen />;
  }

  const activeTabs = user.role === 'vendor' ? vendorTabs : user.role === 'user' ? userTabs : ngoTabs;
  const isVendor = user.role === 'vendor';

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: '#faf8f5' }}>
      {/* ── Top Header ── */}
      <header style={{
        background: 'white',
        borderBottom: '1px solid #e8e2da',
        position: 'sticky', top: 0, zIndex: 50,
      }}>
        <div style={{
          maxWidth: 1440, margin: '0 auto',
          padding: '0 20px',
          height: 64,
          display: 'flex', alignItems: 'center', gap: 14,
        }}>
          <Logo />

          {/* Divider */}
          <div style={{ width: 1, height: 28, background: '#e8e2da', flexShrink: 0 }} />

          {/* Active User / Role Badge */}
          <div style={{
            display: 'flex', alignItems: 'center', gap: 8,
            padding: '5px 12px', borderRadius: 99,
            border: `1.5px solid ${isVendor ? '#e8500a' : '#1a6b3c'}`,
            background: isVendor ? '#fff7ed' : '#f0fdf4',
            color: isVendor ? '#9a3412' : '#166534',
            fontSize: 12, fontWeight: 700,
            whiteSpace: 'nowrap',
          }}>
            {isVendor ? (
              <Store size={15} className="text-brand-600" />
            ) : (
              <ShieldCheck size={15} className="text-forest-600" />
            )}
            <span>{isVendor ? 'Food Vendor:' : 'NGO Portal:'} <strong>{user.name?.split('(')[0]?.trim() || user.name}</strong></span>
          </div>

          {/* Switch Role / Logout button */}
          <button
            onClick={logoutUser}
            style={{
              display: 'flex', alignItems: 'center', gap: 5,
              padding: '5px 10px', borderRadius: 8,
              background: '#f1f5f9', border: '1px solid #cbd5e1',
              color: '#475569', fontSize: 12, fontWeight: 600, cursor: 'pointer',
            }}
            title="Log out and return to Portal Selection Login page"
          >
            <LogOut size={13} />
            <span>Switch Role / Logout</span>
          </button>

          {/* Weather Pill Button */}
          <button
            onClick={() => setShowWeatherModal(true)}
            style={{
              display: 'flex', alignItems: 'center', gap: 6,
              padding: '6px 12px', borderRadius: 99,
              background: weather.spoilage_multiplier > 1.3 ? '#fff1f2' : '#f8fafc',
              border: `1px solid ${weather.spoilage_multiplier > 1.3 ? '#fecdd3' : '#e2e8f0'}`,
              fontSize: 12, fontWeight: 600, color: '#334155', cursor: 'pointer',
              whiteSpace: 'nowrap',
            }}
            title="Click to view weather planning & simulate heatwave/monsoon"
          >
            {weather.temperature_c >= 33 ? (
              <Flame size={14} className="text-rose-600" />
            ) : weather.rainfall_mm > 10 ? (
              <CloudRain size={14} className="text-sky-600" />
            ) : (
              <Sun size={14} className="text-amber-500" />
            )}
            <span>Pune: <strong>{weather.temperature_c}°C</strong></span>
            <span style={{
              fontSize: 10, fontWeight: 700,
              color: weather.spoilage_multiplier > 1.3 ? '#e11d48' : '#16a34a',
            }}>
              ({weather.spoilage_multiplier}x spoilage)
            </span>
          </button>

          {/* Spacer */}
          <div style={{ flex: 1 }} />

          {/* Tab nav */}
          <nav style={{ display: 'flex', gap: 4 }}>
            {activeTabs.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                disabled={id === 'solve' && !instance}
                className={`nav-tab ${tab === id ? 'nav-tab-active' : 'nav-tab-inactive'}`}
                style={{ opacity: id === 'solve' && !instance ? 0.4 : 1 }}
              >
                <Icon size={13} style={{ display: 'inline', marginRight: 5, verticalAlign: 'middle' }} />
                {label}
              </button>
            ))}
          </nav>

          {/* Divider */}
          <div style={{ width: 1, height: 28, background: '#e8e2da', flexShrink: 0 }} />

          {/* Run Demo button */}
          <button
            onClick={runFullDemo}
            disabled={demoRunning}
            style={{
              display: 'flex', alignItems: 'center', gap: 7,
              padding: '7px 16px', borderRadius: 8,
              background: demoRunning ? '#f1ede8' : '#1e293b',
              color: demoRunning ? '#94a3b8' : 'white',
              border: 'none', cursor: demoRunning ? 'not-allowed' : 'pointer',
              fontSize: 13, fontWeight: 600,
              transition: 'all 0.2s',
              whiteSpace: 'nowrap',
              flexShrink: 0,
            }}
            title="Auto-generates a 4x4 instance in Pune and runs both solvers"
          >
            <Play size={13} fill={demoRunning ? '#94a3b8' : 'white'} />
            {demoRunning ? 'Running…' : 'Run Demo'}
          </button>

          {/* Backend status */}
          <BackendPing />
        </div>
      </header>

      {/* ── Main Workspace ── */}
      <main style={{ flex: 1, maxWidth: 1440, margin: '0 auto', width: '100%', padding: '24px' }}>
        {tab === 'admin_portal'    && <AdminPortalScreen onNavigate={setTab} />}
        {tab === 'supplier_portal' && <SupplierPortalScreen onNavigate={setTab} />}
        {tab === 'user_portal'     && <UserPortalScreen />}
        {tab === 'weather'         && <WeatherAnalysisScreen onNavigate={setTab} />}
        {tab === 'setup'           && <SetupScreen onNavigate={setTab} />}
        {tab === 'solve'           && <SolveScreen />}
        {tab === 'benchmark'       && <BenchmarkScreen />}
      </main>

      {/* ── Modals ── */}
      {showWeatherModal && <WeatherWidget onClose={() => setShowWeatherModal(false)} onNavigate={setTab} />}

      {/* ── Footer ── */}
      <footer style={{
        borderTop: '1px solid #e8e2da',
        background: 'white',
        padding: '14px 24px',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <span style={{ fontSize: 12, color: '#94a3b8' }}>
          SproutQ &mdash; Quantum-Assisted Food Redistribution &middot; Pune Metropolitan Network &middot; Hack4Humanity 2026
        </span>
        <span style={{ fontSize: 12, color: '#94a3b8' }}>
          Hybrid Classical-Quantum Optimization (PuLP ILP + Qiskit QAOA)
        </span>
      </footer>
    </div>
  );
}

/* ── Backend ping dot ─────────────────────────────────────────── */
function BackendPing() {
  const [status, setStatus] = useState('checking');

  useEffect(() => {
    let cancelled = false;
    function ping() {
      fetch('http://localhost:8000/health')
        .then(r => { if (!cancelled) setStatus(r.ok ? 'ok' : 'error'); })
        .catch(() => { if (!cancelled) setStatus('error'); });
    }
    ping();
    const id = setInterval(ping, 10_000);
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  const color = { ok: '#16a34a', error: '#dc2626', checking: '#94a3b8' }[status];
  const label = { ok: 'API connected', error: 'API offline', checking: 'Connecting' }[status];

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexShrink: 0 }}>
      <span style={{
        width: 7, height: 7, borderRadius: '50%',
        background: color,
        animation: status !== 'ok' ? 'pulse 1.5s ease-in-out infinite' : 'none',
      }} />
      <span style={{ fontSize: 12, color: '#94a3b8', whiteSpace: 'nowrap' }}>{label}</span>
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <Shell />
    </AppProvider>
  );
}
