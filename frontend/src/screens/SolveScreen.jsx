import { useState, useEffect, useRef } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import {
  Cpu, Atom, GitCompare, Loader2, ChevronRight,
  CheckCircle, AlertCircle, Info, RotateCcw, HelpCircle,
  ChevronDown, ChevronUp, Lightbulb, TrendingUp, Clock, Target,
  Thermometer, Sun, CloudRain, Flame, Box, ShieldCheck, FileText, CheckCircle2
} from 'lucide-react';
import MapView from '../components/MapView';
import MetricsSidebar from '../components/MetricsSidebar';
import ComparisonTable from '../components/ComparisonTable';

/* ── Live Quantum Status Card ─────────────────────────────────────── */
function QAOALiveProgressCard({ elapsedSec }) {
  return (
    <div className="p-4 bg-orange-50 border border-orange-200 rounded-xl space-y-3">
      <div className="flex items-center justify-between">
        <span className="font-bold text-sm text-brand-800 flex items-center gap-2">
          <Loader2 size={16} className="text-brand-600 animate-spin" />
          Simulating QAOA Circuit...
        </span>
        <span className="text-xs font-mono font-bold text-brand-700 bg-orange-100 px-2 py-0.5 rounded">
          {elapsedSec.toFixed(1)}s elapsed
        </span>
      </div>
      <p className="text-xs text-gray-600">
        Running baseline QAOA on a classical simulator; qubit count depends on eligible pairs.
      </p>
      <div className="w-full bg-orange-200 h-1.5 rounded-full overflow-hidden">
        <div className="bg-brand-600 h-full w-2/3 animate-pulse rounded-full" />
      </div>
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
        This local simulation does not establish quantum speedup or city-scale performance.
      </p>
    </div>
  );
}

/* ── Model Formulations collapsible panel ───────────────────────────── */
function ModelFormulationsExplainer() {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border-2 border-indigo-100 bg-indigo-50 overflow-hidden">
      <button
        onClick={() => setOpen(v => !v)}
        className="w-full flex items-center justify-between px-4 py-3 text-indigo-900 font-bold text-sm hover:bg-indigo-100 transition-colors"
      >
        <span className="flex items-center gap-2">
          <Lightbulb size={16} className="text-indigo-500" />
          Formulation Differences (LP vs Binary vs QAOA)
        </span>
        {open ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
      </button>
      {open && (
        <div className="px-4 pb-4 space-y-3 text-sm text-indigo-900">
          <div className="flex gap-3 p-3 bg-green-50 rounded-lg border border-green-200">
            <span className="text-xl shrink-0">🟢</span>
            <div>
              <p className="font-bold text-green-800">Continuous LP (Mass Flow in kg)</p>
              <p className="text-green-700 mt-0.5 text-xs">
                Fractional splits across transport routes. Directly models vehicle capacities, road transit times, and thermal spoilage mitigation.
              </p>
            </div>
          </div>
          <div className="flex gap-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
            <span className="text-xl shrink-0">📦</span>
            <div>
              <p className="font-bold text-blue-800">Capacity-Constrained Binary (Whole Batches)</p>
              <p className="text-blue-700 mt-0.5 text-xs">
                Indivisible batch routing with strict recipient storage capacity limits (sum of x_ij * s_i &le; C_j). Recipient demand and per-transfer vehicle limits are not enforced in this binary model.
              </p>
            </div>
          </div>
          <div className="flex gap-3 p-3 bg-purple-50 rounded-lg border border-purple-200">
            <span className="text-xl shrink-0">⚛️</span>
            <div>
              <p className="font-bold text-purple-800">Baseline QAOA QUBO (no recipient capacities)</p>
              <p className="text-purple-700 mt-0.5 text-xs">
                Maps each source-NGO edge to a binary qubit variable x_ij in [0, 1]. Enforces source exclusivity via quadratic penalty P * sum over unordered conflicting pairs x_ij x_ik.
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

  const gap = compareResult?.comparison?.optimality_gap_pct ?? null;
  const qaoaUnavailable = quantumResult?.status === 'UNAVAILABLE_NO_QISKIT';

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      {/* Classical card */}
      <div className="bg-white rounded-2xl border-2 border-green-200 p-4 space-y-1 shadow-sm">
        <p className="text-xs font-bold text-green-600 uppercase tracking-wider">
          🟢 Classical ({classicalResult?.solver === 'classical_binary_capacity' ? 'Capacity Binary' : classicalResult?.solver === 'classical_binary_baseline' ? 'Baseline Binary' : 'Continuous LP'})
        </p>
        {classicalResult ? (
          <>
            <p className="text-3xl font-extrabold text-gray-900 tabular-nums">
              {classicalResult.objective_value?.toFixed(2) ?? '—'}
            </p>
            <p className="text-xs text-gray-500">
              {!classicalResult.solver || classicalResult.solver === 'classical_continuous' ? 'mass flow score (kg basis)' : 'discrete QUBO score'}
            </p>
            <div className="flex items-center gap-1 text-xs text-gray-500 pt-1">
              <Clock size={12} />
              {classicalResult.runtime_sec?.toFixed(4) ?? classicalResult.runtime_s?.toFixed(3)}s runtime
            </div>
          </>
        ) : <p className="text-gray-400 text-sm">Not run yet</p>}
      </div>

      {/* Quantum card */}
      <div className="bg-white rounded-2xl border-2 border-purple-200 p-4 space-y-1 shadow-sm">
        <p className="text-xs font-bold text-purple-600 uppercase tracking-wider">⚛️ QAOA Quantum</p>
        {quantumResult ? (
          qaoaUnavailable ? (
            <>
              <p className="text-lg font-bold text-amber-700 mt-1">QAOA unavailable</p>
              <p className="text-xs text-gray-500">Qiskit unavailable in the running API environment</p>
              <p className="text-xs text-blue-600 pt-1">No live quantum result</p>
            </>
          ) : (
            <>
              <p className="text-3xl font-extrabold text-gray-900 tabular-nums">
                {quantumResult.objective_value?.toFixed(2) ?? '—'}
              </p>
              <p className="text-xs text-gray-500">QUBO objective score</p>
              <div className="flex items-center gap-1 text-xs text-gray-500 pt-1">
                <Clock size={12} />
                {quantumResult.runtime_sec?.toFixed(2)}s runtime
              </div>
            </>
          )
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
              {gap.toFixed(2)}%
            </p>
            <p className="text-xs text-gray-500">QAOA vs same-model baseline exact</p>
            <p className={`text-xs font-semibold pt-1 ${
              gap < 2 ? 'text-green-600' : gap < 5 ? 'text-green-600' : 'text-amber-600'
            }`}>
              {gap < 0.01 ? '✅ Global optimum reached (0.00% gap)' : gap < 5 ? '✅ Strong convergence' : '⚠️ Suboptimal'}
            </p>
          </>
        ) : (
          <>
            <p className="text-xl font-bold text-gray-400 tabular-nums mt-1">
              {qaoaUnavailable ? 'Unavailable' : '—'}
            </p>
            <p className="text-xs text-gray-500">
              {qaoaUnavailable ? 'No live optimality gap' : 'Run comparison to evaluate'}
            </p>
          </>
        )}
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
    error, setError, clearError,
    resetAll,
  } = useApp();

  const [classicalModel, setClassicalModel] = useState('continuous');
  const [showQInfo, setShowQInfo] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const timerRef = useRef(null);

  // Timer tracking for real elapsed duration
  const startTimer = () => {
    setElapsedSec(0);
    const start = performance.now();
    timerRef.current = setInterval(() => {
      setElapsedSec((performance.now() - start) / 1000);
    }, 100);
  };

  const stopTimer = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  };

  useEffect(() => {
    return () => stopTimer();
  }, []);

  async function handleClassical() {
    if (!instanceId || loadingClassical || loadingQuantum || loadingCompare) return;
    setLoadingClassical(true);
    clearError();
    setClassicalResult(null);
    setCompareResult(null);
    try {
      const res = await api.solveClassical(instanceId, weather, classicalModel);
      setClassicalResult(res);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      setLoadingClassical(false);
    }
  }

  async function handleQuantum() {
    if (!instanceId || loadingClassical || loadingQuantum || loadingCompare) return;
    setLoadingQuantum(true);
    clearError();
    setQuantumResult(null);
    setCompareResult(null);
    startTimer();
    try {
      const res = await api.solveQuantum(instanceId, 2, weather);
      setQuantumResult(res);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      stopTimer();
      setLoadingQuantum(false);
    }
  }

  async function handleCompare() {
    if (!instanceId || loadingClassical || loadingQuantum || loadingCompare) return;
    setClassicalResult(null);
    setLoadingCompare(true);
    clearError();
    setQuantumResult(null);
    setCompareResult(null);
    startTimer();
    try {
      const res = await api.solveCompare(instanceId, weather);
      setCompareResult(res);
      setClassicalResult(res.classical_ilp);
      setQuantumResult(res.qaoa);
    } catch (e) {
      setError(friendlyError(e.message));
    } finally {
      stopTimer();
      setLoadingCompare(false);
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
            Redistribution Solvers & Comparison
          </h2>
          <p className="text-gray-500 mt-1">
            Execute classical Continuous LP, Capacity-Constrained Binary MILP, and simulated Quantum QAOA with weather awareness.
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
                  Weather ({weather.source_label || 'Scenario / provenance unspecified'}; {weather.observed_at ? new Date(weather.observed_at * 1000).toISOString() : 'no observation timestamp'}; age {weather.age_seconds != null ? Math.round(weather.age_seconds) + 's' : 'N/A'}{weather.stale ? '; stale' : ''}): {weather.temperature_c}°C &bull; {weather.condition || 'Clear'}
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
                Thermal Spoilage Acceleration: <strong>{weather.spoilage_multiplier}x</strong> &bull; Rain Road Friction: <strong>+{Math.round(((weather.transit_delay_multiplier || 1.0) - 1.0) * 100)}%</strong> &bull; Urgency Priority Weight: <strong>{(5.0 * (weather.spoilage_multiplier || 1.15)).toFixed(2)}</strong>.
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="flex flex-col xl:flex-row gap-6 flex-1 min-h-0">
        {/* ── Left: controls + formulations + metrics ── */}
        <div className="flex flex-col gap-4 w-full xl:w-80 shrink-0">
          <ModelFormulationsExplainer />

          {/* Action buttons */}
          <div className="card space-y-4">
            <div>
              <label className="block text-xs font-bold uppercase tracking-wider text-gray-600 mb-1.5">
                Classical Solver Formulation
              </label>
              <select
                value={classicalModel}
                onChange={(e) => setClassicalModel(e.target.value)}
                disabled={anyLoading}
                className="w-full text-sm font-semibold rounded-xl border border-gray-300 p-2.5 bg-white text-gray-800 focus:ring-2 focus:ring-emerald-500 focus:outline-none"
              >
                <option value="continuous">Continuous LP (Mass Flow kg)</option>
                <option value="binary_capacity">Capacity-Constrained Binary</option>
                <option value="binary_baseline">Research Baseline (Separable)</option>
              </select>
            </div>

            {/* Classical Button */}
            <button
              onClick={handleClassical}
              disabled={anyLoading}
              className="btn-secondary w-full justify-center"
            >
              {loadingClassical
                ? <><Loader2 size={18} className="animate-spin" /> Solving Classical...</>
                : <><Cpu size={18} /> Solve with Classical</>
              }
            </button>

            {/* Quantum Button */}
            <div className="relative">
              <button
                onClick={handleQuantum}
                disabled={anyLoading}
                className="btn-primary w-full justify-center"
              >
                {loadingQuantum
                  ? <><Loader2 size={18} className="animate-spin" /> Running QAOA...</>
                  : <><Atom size={18} /> Run Quantum QAOA (Simulated)</>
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
                className="btn-outline w-full justify-center text-sm"
              >
                {loadingCompare
                  ? <><Loader2 size={18} className="animate-spin" /> Running Comparison...</>
                  : <><GitCompare size={18} /> Run Full Solver Comparison</>
                }
              </button>
              <p className="text-xs text-gray-400 mt-2 text-center">
                Solves continuous LP, capacity-constrained binary, and baseline QUBO
              </p>
            </div>
          </div>

          {/* Real-time QAOA progress card */}
          {(loadingQuantum || loadingCompare) && (
            <QAOALiveProgressCard elapsedSec={elapsedSec} />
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
          {(classicalResult || quantumResult || compareResult) && (
            <div className="card">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Optimization Comparison & Formulation Audit</h3>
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
