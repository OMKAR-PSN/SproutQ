import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import {
  Cpu, Atom, GitCompare, Loader2, ChevronRight,
  CheckCircle, AlertCircle, Info, RotateCcw, HelpCircle,
  ChevronDown, ChevronUp, Lightbulb, TrendingUp, Clock, Target,
  Thermometer, Sun, CloudRain, Flame,
} from 'lucide-react';
import MapView from '../components/MapView';
import MetricsSidebar from '../components/MetricsSidebar';
import ComparisonTable from '../components/ComparisonTable';

/* ── QAOA animated loading status ─────────────────────────────────── */
const QAOA_PHASES = [
  { text: 'Building Weather-Aware QUBO formulation…', ms: 0 },
  { text: 'Encoding into quantum circuit Hamiltonian…', ms: 1200 },
  { text: 'Running QAOA parameter optimisation loop…', ms: 2400 },
  { text: 'Sampling optimal redistribution state…', ms: 3800 },
  { text: 'Decoding quantum measurement…', ms: 5200 },
];

function QAOALoadingCard({ phase }) {
  return (
    <div className="p-4 bg-orange-50 border border-orange-200 rounded-xl space-y-2">
      {QAOA_PHASES.map((p, i) => {
        const current = QAOA_PHASES.findIndex(x => x.text === phase);
        const done    = i < current;
        const active  = i === current;
        return (
          <div key={i} className={`flex items-center gap-3 text-sm font-medium transition-all duration-300 ${
            active ? 'opacity-100' : done ? 'opacity-60' : 'opacity-25'
          }`}>
            {done   && <CheckCircle size={16} className="text-forest-500 shrink-0" />}
            {active && <Loader2     size={16} className="text-brand-600 animate-spin shrink-0" />}
            {!done && !active && <ChevronRight size={16} className="text-gray-300 shrink-0" />}
            <span className={active ? 'text-brand-700 font-semibold' : 'text-gray-600'}>{p.text}</span>
          </div>
        );
      })}
    </div>
  );
}

/* ── Quantum Why? popover ────────────────────────────────── */
function QuantumInfoPopover({ onClose }) {
  return (
    <div className="quantum-popover">
      <button
        onClick={onClose}
        className="absolute top-2 right-3 text-amber-400 hover:text-amber-600 text-lg"
      >×</button>
      <p className="font-bold text-amber-900 mb-1">Why a 4×4 demo instance?</p>
      <p>
        Each source–NGO pair maps to <strong>one qubit</strong>. Classical
        computers can simulate up to ~20 qubits before exponential scaling limits memory.
        On actual quantum QPUs (like IBM Quantum Heron), the same QAOA formulation scales polynomially to city-wide food redistribution grids.
      </p>
    </div>
  );
}

/* ── Why Two Solvers? collapsible panel ───────────────────────────── */
function WhyTwoSolvers() {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border-2 border-indigo-100 bg-indigo-50 overflow-hidden">
      <button
        onClick={() => setOpen(v => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-indigo-900 font-bold text-sm hover:bg-indigo-100 transition-colors"
      >
        <span className="flex items-center gap-2">
          <Lightbulb size={16} className="text-indigo-500" />
          Why Hybrid Classical + Quantum?
        </span>
        {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
      </button>
      {open && (
        <div className="px-4 pb-4 space-y-3 text-sm text-indigo-900">
          <div className="flex gap-3 p-3 bg-green-50 rounded-lg border border-green-200">
            <span className="text-xl shrink-0">🟢</span>
            <div>
              <p className="font-bold text-green-800">Classical Mixed-Integer LP (MILP)</p>
              <p className="text-green-700 mt-0.5">
                Evaluates fractional continuous splits, vehicle constraints, and weather urgency factors across hundreds of food nodes.
              </p>
            </div>
          </div>
          <div className="flex gap-3 p-3 bg-purple-50 rounded-lg border border-purple-200">
            <span className="text-xl shrink-0">⚛️</span>
            <div>
              <p className="font-bold text-purple-800">Quantum QAOA Formulation</p>
              <p className="text-purple-700 mt-0.5">
                Solves the combinatorial NP-hard matching problem via Ising Hamiltonians and thermal decay penalties, exploring all assignment superpositions simultaneously.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/* ── Big Metric Cards ─────────────────────────────────────────────── */
function MetricCards({ classicalResult, quantumResult, compareResult }) {
  if (!classicalResult && !quantumResult) return null;

  const gap = compareResult?.optimality_gap_pct ?? null;

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      {/* Classical card */}
      <div className="bg-white rounded-2xl border-2 border-green-200 p-4 space-y-1 shadow-sm">
        <p className="text-xs font-bold text-green-600 uppercase tracking-wider">🟢 Classical ILP</p>
        {classicalResult ? (
          <>
            <p className="text-3xl font-extrabold text-gray-900 tabular-nums">
              {classicalResult.objective_value?.toFixed(0) ?? '—'}
            </p>
            <p className="text-xs text-gray-500">objective efficiency score</p>
            <div className="flex items-center gap-1 text-xs text-gray-500 pt-1">
              <Clock size={12} />
              {classicalResult.runtime_s?.toFixed(3)}s runtime
            </div>
          </>
        ) : <p className="text-gray-400 text-sm">Not run yet</p>}
      </div>

      {/* Quantum card */}
      <div className="bg-white rounded-2xl border-2 border-purple-200 p-4 space-y-1 shadow-sm">
        <p className="text-xs font-bold text-purple-600 uppercase tracking-wider">⚛️ QAOA Quantum</p>
        {quantumResult ? (
          <>
            <p className="text-3xl font-extrabold text-gray-900 tabular-nums">
              {quantumResult.objective_value?.toFixed(0) ?? '—'}
            </p>
            <p className="text-xs text-gray-500">QUBO objective score</p>
            <div className="flex items-center gap-1 text-xs text-gray-500 pt-1">
              <Clock size={12} />
              {quantumResult.runtime_s?.toFixed(2)}s runtime
            </div>
          </>
        ) : <p className="text-gray-400 text-sm">Not run yet</p>}
      </div>

      {/* Optimality gap */}
      <div className={`bg-white rounded-2xl border-2 p-4 space-y-1 shadow-sm ${
        gap !== null ? (gap < 5 ? 'border-green-300' : 'border-amber-300') : 'border-gray-200'
      }`}>
        <p className="text-xs font-bold text-gray-500 uppercase tracking-wider">🏆 Optimality Gap</p>
        {gap !== null ? (
          <>
            <p className={`text-3xl font-extrabold tabular-nums ${
              gap < 5 ? 'text-green-600' : 'text-amber-600'
            }`}>
              {gap.toFixed(1)}%
            </p>
            <p className="text-xs text-gray-500">QAOA vs Exact Brute-Force</p>
            <p className={`text-xs font-semibold pt-1 ${
              gap < 5 ? 'text-green-600' : 'text-amber-600'
            }`}>
              {gap < 2 ? '✅ Near-optimal — quantum verified!' : gap < 5 ? '✅ Strong convergence' : '⚠️ Suboptimal'}
            </p>
          </>
        ) : <p className="text-gray-400 text-sm">Run comparison to evaluate gap</p>}
      </div>
    </div>
  );
}

function friendlyError(raw) {
  if (!raw) return raw;
  if (raw.toLowerCase().includes('failed to fetch') ||
      raw.toLowerCase().includes('networkerror') ||
      raw.toLowerCase().includes('load failed')) {
    return 'Cannot reach the backend (http://localhost:8000). Make sure the FastAPI server is running, then try again.';
  }
  return raw;
}

export default function SolveScreen() {
  const {
    instance, instanceId,
    puneNgos, needyRequests, weather,
    classicalResult, setClassicalResult,
    quantumResult,   setQuantumResult,
    compareResult,   setCompareResult,
    loadingClassical, setLoadingClassical,
    loadingQuantum,   setLoadingQuantum,
    loadingCompare,   setLoadingCompare,
    quantumPhase,     setQuantumPhase,
    error, setError, clearError,
    resetAll,
  } = useApp();

  const [showQInfo, setShowQInfo] = useState(false);

  async function runQuantumPhases() {
    for (const p of QAOA_PHASES) {
      await new Promise(r => setTimeout(r, p.ms));
      setQuantumPhase(p.text);
    }
  }

  async function handleClassical() {
    if (!instanceId) return;
    setLoadingClassical(true);
    clearError();
    try {
      const res = await api.solveClassical(instanceId, weather);
      setClassicalResult(res);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      setLoadingClassical(false);
    }
  }

  async function handleQuantum() {
    if (!instanceId) return;
    setLoadingQuantum(true);
    clearError();
    setQuantumPhase(QAOA_PHASES[0].text);
    const phasePromise = runQuantumPhases();
    try {
      const res = await api.solveQuantum(instanceId, 2, weather);
      await phasePromise;
      setQuantumResult(res);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      setLoadingQuantum(false);
      setQuantumPhase('');
    }
  }

  async function handleCompare() {
    if (!instanceId) return;
    setLoadingCompare(true);
    clearError();
    setQuantumPhase(QAOA_PHASES[0].text);
    const phasePromise = runQuantumPhases();
    try {
      const res = await api.solveCompare(instanceId, weather);
      await phasePromise;
      setCompareResult(res);
      setClassicalResult(res.classical_ilp);
      setQuantumResult(res.qaoa);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      setLoadingCompare(false);
      setQuantumPhase('');
    }
  }

  const anyLoading = loadingClassical || loadingQuantum || loadingCompare;

  if (!instance) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-gray-400 gap-4 py-16">
        <AlertCircle size={56} className="text-orange-200" />
        <p className="text-xl font-semibold text-gray-700">No Pune instance generated yet</p>
        <p className="text-base text-gray-500">Go to Setup or Admin portal and generate a scenario first.</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6 h-full">
      {/* Header + reset */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <Cpu size={32} className="text-brand-600" />
            Quantum & ILP Redistribution Solvers
          </h2>
          <p className="text-gray-500 mt-1">
            Execute classical Mixed-Integer Linear Programming and Quantum Approximate Optimization Algorithm (QAOA) with weather penalties.
          </p>
        </div>

        <button
          onClick={resetAll}
          disabled={anyLoading}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl border-2 border-gray-200 text-gray-600 hover:border-brand-300 hover:text-brand-700 font-semibold transition-all duration-200 text-base disabled:opacity-40"
          title="Clear all results and return to setup"
        >
          <RotateCcw size={18} />
          New Demo
        </button>
      </div>

      {/* Error dismissible */}
      {error && (
        <div className="flex items-start gap-3 p-4 bg-red-50 border-2 border-red-200 rounded-xl text-red-800">
          <AlertCircle size={22} className="mt-0.5 shrink-0" />
          <div className="flex-1">
            <p className="font-bold">Something went wrong</p>
            <p className="text-sm mt-0.5">{error}</p>
          </div>
          <button
            onClick={clearError}
            className="text-red-400 hover:text-red-600 text-2xl leading-none mt-0.5"
          >×</button>
        </div>
      )}

      {/* Active Weather Intelligence Bar */}
      {weather && (
        <div className="p-3.5 rounded-xl border flex flex-col sm:flex-row sm:items-center justify-between gap-3 shadow-sm" style={{
          background: weather.spoilage_multiplier >= 1.5 ? '#fff1f2' : '#f0fdf4',
          borderColor: weather.spoilage_multiplier >= 1.5 ? '#fecdd3' : '#bbf7d0',
        }}>
          <div className="flex items-center gap-3">
            {weather.temperature_c >= 33 ? (
              <Flame size={22} className="text-rose-600 shrink-0" />
            ) : weather.rainfall_mm > 10 ? (
              <CloudRain size={22} className="text-sky-600 shrink-0" />
            ) : (
              <Sun size={22} className="text-amber-600 shrink-0" />
            )}
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-sm text-slate-900">
                  Pune Weather Intelligence Active: {weather.temperature_c}°C &bull; {weather.condition || 'Clear'}
                </span>
                <span style={{
                  fontSize: 10, fontWeight: 700,
                  background: weather.spoilage_multiplier >= 1.5 ? '#e11d48' : '#16a34a',
                  color: 'white', padding: '2px 7px', borderRadius: 99,
                }}>
                  {weather.risk_level || 'OPTIMAL'}
                </span>
              </div>
              <p className="text-xs text-slate-600 mt-0.5">
                Arrhenius decay acceleration: <strong>{weather.spoilage_multiplier}x</strong> &bull; Rain road transit friction: <strong>+{Math.round(((weather.transit_delay_multiplier || 1.0) - 1.0) * 100)}%</strong> &bull; QAOA Hamiltonian urgency weight calibrated to <strong>{(5.0 * (weather.spoilage_multiplier || 1.15)).toFixed(2)}</strong>.
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="flex flex-col xl:flex-row gap-6 flex-1 min-h-0">
        {/* ── Left: buttons + explainer + metrics ── */}
        <div className="flex flex-col gap-4 w-full xl:w-80 shrink-0">
          <WhyTwoSolvers />

          {/* Action buttons */}
          <div className="card space-y-3">
            <h3 className="font-bold text-gray-800 text-lg">Run Solvers</h3>

            {/* Classical */}
            <button
              onClick={handleClassical}
              disabled={anyLoading}
              className="btn-secondary w-full justify-center"
            >
              {loadingClassical
                ? <><Loader2 size={20} className="animate-spin" /> Solving…</>
                : <><Cpu size={20} /> Run Classical ILP</>
              }
            </button>

            {/* Quantum */}
            <div className="relative">
              <button
                onClick={handleQuantum}
                disabled={anyLoading}
                className="btn-primary w-full justify-center"
              >
                {loadingQuantum
                  ? <><Loader2 size={20} className="animate-spin" /> Quantum Running…</>
                  : <><Atom size={20} /> Run Quantum (QAOA)</>
                }
              </button>

              <button
                onClick={() => setShowQInfo(v => !v)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-white/70 hover:text-white transition-colors"
                title="Why is this limited to small instances?"
              >
                <HelpCircle size={18} />
              </button>

              {showQInfo && (
                <QuantumInfoPopover onClose={() => setShowQInfo(false)} />
              )}
            </div>

            <div className="border-t border-orange-100 pt-3">
              <button
                onClick={handleCompare}
                disabled={anyLoading}
                className="btn-outline w-full justify-center"
              >
                {loadingCompare
                  ? <><Loader2 size={20} className="animate-spin" /> Comparing…</>
                  : <><GitCompare size={20} /> Run Full Comparison</>
                }
              </button>
              <p className="text-xs text-gray-400 mt-2 text-center">
                Runs all solvers + evaluates exact optimality gap in Pune grid
              </p>
            </div>
          </div>

          {/* QAOA phase progress */}
          {(loadingQuantum || loadingCompare) && quantumPhase && (
            <div className="card p-4">
              <p className="font-bold text-brand-700 mb-2 flex items-center gap-2">
                <Atom size={18} className="animate-pulse" /> Quantum Progress
              </p>
              <QAOALoadingCard phase={quantumPhase} />
            </div>
          )}

          {/* Metrics sidebar */}
          <div className="card">
            <h3 className="font-bold text-gray-800 text-lg mb-4">Metrics</h3>
            <MetricsSidebar
              classicalResult={classicalResult}
              quantumResult={quantumResult}
            />
            {!classicalResult && !quantumResult && (
              <p className="text-gray-400 text-sm text-center py-4">
                Run a solver to view optimization metrics.
              </p>
            )}
          </div>
        </div>

        {/* ── Right: metric cards + map + table ── */}
        <div className="flex flex-col gap-4 flex-1 min-h-0">
          <MetricCards
            classicalResult={classicalResult}
            quantumResult={quantumResult}
            compareResult={compareResult}
          />

          {/* Map with weather + Pune NGOs */}
          <div className="card flex-1 min-h-0 p-2">
            <div className="h-full min-h-80 rounded-xl overflow-hidden">
              <MapView
                instance={instance}
                allNgos={puneNgos}
                needyRequests={needyRequests}
                classicalResult={classicalResult}
                quantumResult={quantumResult}
                weather={weather}
                showAllPuneNgos={false}
              />
            </div>
          </div>

          {/* Comparison table */}
          {(classicalResult || quantumResult) && (
            <div className="card">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Side-by-Side Optimization Comparison</h3>
              <ComparisonTable
                classicalResult={classicalResult}
                quantumResult={quantumResult}
                compareResult={compareResult}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
