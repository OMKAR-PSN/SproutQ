import { CheckCircle, AlertTriangle, AlertCircle, Cpu, Atom, ShieldCheck, Box, Info } from 'lucide-react';

function Gap({ pct }) {
  const good = pct !== null && pct !== undefined && Math.abs(pct) < 5;
  return (
    <span className={`font-bold ${good ? 'text-forest-600' : 'text-brand-600'}`}>
      {pct != null ? `${pct.toFixed(2)}%` : '—'}
    </span>
  );
}

export default function ComparisonTable({ classicalResult, quantumResult, compareResult }) {
  if (!classicalResult && !quantumResult && !compareResult) return null;

  const continuous = compareResult?.classical_ilp ?? (classicalResult?.solver === 'classical_continuous' ? classicalResult : null);
  const capBinary  = compareResult?.capacity_constrained_binary ?? (classicalResult?.solver === 'classical_binary_capacity' ? classicalResult : null);
  const baselineEx = compareResult?.exact_binary ?? (classicalResult?.solver === 'classical_binary_baseline' ? classicalResult : null);
  const qaoa       = compareResult?.qaoa ?? quantumResult;
  const cmp        = compareResult?.comparison;

  const qaoaUnavailable = qaoa?.status === 'UNAVAILABLE_NO_QISKIT';

  // Check if baseline overloads capacity
  const baselineOverload = (baselineEx?.validation?.warnings?.length ?? 0) > 0;

  return (
    <div className="space-y-4">
      <div className="overflow-x-auto">
        <table className="w-full text-sm border-collapse bg-white rounded-xl overflow-hidden border border-gray-200">
          <thead>
            <tr className="bg-gray-50 border-b-2 border-gray-200 text-gray-700">
              <th className="py-3 px-4 text-left font-bold">Metric / Aspect</th>
              <th className="py-3 px-4 text-center font-bold text-emerald-800 bg-emerald-50/50">
                <span className="inline-flex items-center gap-1.5">
                  <Cpu size={15} className="text-emerald-600" /> Continuous LP
                </span>
                <span className="block text-xs font-normal text-emerald-600">Continuous flow (kg)</span>
              </th>
              <th className="py-3 px-4 text-center font-bold text-blue-800 bg-blue-50/50">
                <span className="inline-flex items-center gap-1.5">
                  <Box size={15} className="text-blue-600" /> Capacity Binary
                </span>
                <span className="block text-xs font-normal text-blue-600">Discrete whole batches</span>
              </th>
              <th className="py-3 px-4 text-center font-bold text-gray-700 bg-gray-50">
                <span className="inline-flex items-center gap-1.5">
                  <ShieldCheck size={15} className="text-gray-500" /> Baseline QUBO Exact
                </span>
                <span className="block text-xs font-normal text-gray-500">Source-separable exact</span>
              </th>
              <th className="py-3 px-4 text-center font-bold text-orange-800 bg-orange-50/50">
                <span className="inline-flex items-center gap-1.5">
                  <Atom size={15} className="text-orange-600" /> Simulated QAOA
                </span>
                <span className="block text-xs font-normal text-orange-600">Baseline statevector simulation</span>
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {/* Objective Value */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Objective Score</td>
              <td className="py-3 px-4 text-center font-mono font-bold text-emerald-700 bg-emerald-50/30">
                {continuous?.objective_value != null ? continuous.objective_value.toFixed(2) : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono font-bold text-blue-700 bg-blue-50/30">
                {capBinary?.objective_value != null ? capBinary.objective_value.toFixed(4) : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono font-bold text-gray-700">
                {baselineEx?.objective_value != null ? baselineEx.objective_value.toFixed(4) : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono font-bold text-orange-700 bg-orange-50/30">
                {qaoaUnavailable ? (
                  <span className="text-xs font-medium text-amber-700">Unavailable (Qiskit missing)</span>
                ) : (
                  qaoa?.objective_value != null ? qaoa.objective_value.toFixed(4) : '—'
                )}
              </td>
            </tr>

            {/* Runtime */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Runtime</td>
              <td className="py-3 px-4 text-center font-mono text-gray-700 bg-emerald-50/30">
                {continuous?.runtime_sec != null ? `${continuous.runtime_sec.toFixed(4)} s` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono text-gray-700 bg-blue-50/30">
                {capBinary?.runtime_sec != null ? `${capBinary.runtime_sec.toFixed(4)} s` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono text-gray-700">
                {baselineEx?.runtime_sec != null ? `${baselineEx.runtime_sec.toFixed(4)} s` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-mono text-gray-700 bg-orange-50/30">
                {qaoaUnavailable ? (
                  <span className="text-xs text-gray-500">— (no live execution)</span>
                ) : (
                  qaoa?.runtime_sec != null ? `${qaoa.runtime_sec.toFixed(2)} s` : '—'
                )}
              </td>
            </tr>

            {/* Allocation Units */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Allocation Model</td>
              <td className="py-3 px-4 text-center text-xs text-gray-600 bg-emerald-50/30">
                Continuous kg splits
              </td>
              <td className="py-3 px-4 text-center text-xs text-gray-600 bg-blue-50/30">
                Indivisible whole batch
              </td>
              <td className="py-3 px-4 text-center text-xs text-gray-600">
                Indivisible whole batch
              </td>
              <td className="py-3 px-4 text-center text-xs text-gray-600 bg-orange-50/30">
                Indivisible whole batch (QUBO)
              </td>
            </tr>

            {/* Recipient Storage Feasibility */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Recipient Storage Cap</td>
              <td className="py-3 px-4 text-center bg-emerald-50/30">
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-full">
                  <CheckCircle size={12} /> Enforced by model
                </span>
              </td>
              <td className="py-3 px-4 text-center bg-blue-50/30">
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-blue-700 bg-blue-100 px-2 py-0.5 rounded-full">
                  <CheckCircle size={12} /> Enforced by model
                </span>
              </td>
              <td className="py-3 px-4 text-center">
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-800 bg-amber-100 px-2 py-0.5 rounded-full">
                  <AlertTriangle size={12} /> Not constrained
                </span>
              </td>
              <td className="py-3 px-4 text-center bg-orange-50/30">
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-800 bg-amber-100 px-2 py-0.5 rounded-full">
                  <AlertTriangle size={12} /> Not constrained
                </span>
              </td>
            </tr>

            {/* Total Food Shipped */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Total Shipped</td>
              <td className="py-3 px-4 text-center font-medium text-emerald-700 bg-emerald-50/30">
                {continuous?.total_shipped_kg != null ? `${continuous.total_shipped_kg} kg` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-medium text-blue-700 bg-blue-50/30">
                {capBinary?.total_shipped_kg != null ? `${capBinary.total_shipped_kg} kg` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-medium text-gray-700">
                {baselineEx?.total_shipped_kg != null ? `${baselineEx.total_shipped_kg} kg` : '—'}
              </td>
              <td className="py-3 px-4 text-center font-medium text-orange-700 bg-orange-50/30">
                {qaoaUnavailable ? '—' : '—'}
              </td>
            </tr>

            {/* Solution Feasibility / Validation */}
            <tr className="hover:bg-gray-50">
              <td className="py-3 px-4 font-semibold text-gray-800">Validator Audit</td>
              <td className="py-3 px-4 text-center bg-emerald-50/30">
                <span className="text-xs font-bold text-emerald-700">{continuous?.validation ? (continuous.validation.is_valid ? 'Valid' : 'Invalid') : 'Not evaluated'}</span>
              </td>
              <td className="py-3 px-4 text-center bg-blue-50/30">
                <span className="text-xs font-bold text-blue-700">{capBinary?.validation ? (capBinary.validation.is_valid ? 'Valid' : 'Invalid') : 'Not evaluated'}</span>
              </td>
              <td className="py-3 px-4 text-center">
                <span className="text-xs font-bold text-amber-700">{baselineEx?.validation ? (baselineEx.validation.warnings?.join('; ') || 'No reported warnings') : 'Not evaluated'}</span>
              </td>
              <td className="py-3 px-4 text-center bg-orange-50/30">
                {qaoaUnavailable ? (
                  <span className="text-xs text-gray-400">Not evaluated</span>
                ) : (
                  <span className="text-xs font-bold text-orange-700">Not independently evaluated</span>
                )}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      {/* Capacity Warning Banner */}
      {baselineOverload && (
        <div className="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-900 text-xs flex items-start gap-2.5">
          <AlertTriangle size={18} className="text-amber-600 shrink-0 mt-0.5" />
          <div>
            <strong>Operational Capacity Caution:</strong> The Baseline Binary QUBO formulation enforces source exclusivity (each donor sends to at most 1 NGO), but lacks shared recipient storage capacity constraints. Review the current validator warnings before interpreting an allocation.
          </div>
        </div>
      )}

      {/* Optimality Gap Banner (if QAOA ran) */}
      {cmp?.optimality_gap_pct != null && !qaoaUnavailable && (
        <div className="p-4 rounded-xl bg-orange-50 border border-orange-200 flex items-center justify-between">
          <div className="flex items-center gap-3">
            {Math.abs(cmp.optimality_gap_pct) < 5 ? (
              <CheckCircle size={24} className="text-forest-600 shrink-0" />
            ) : (
              <AlertCircle size={24} className="text-brand-600 shrink-0" />
            )}
            <div>
              <span className="font-bold text-gray-800">QAOA vs Baseline Exact Optimality Gap: </span>
              <Gap pct={cmp.optimality_gap_pct} />
              <span className="ml-3 text-gray-500 text-xs">
                ({compareResult.n_qubits} qubits &bull; p=2 QAOA)
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Honest Qiskit status note if Qiskit is not in web env */}
      {qaoaUnavailable && (
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-xl text-slate-700 text-xs flex items-start gap-2">
          <Info size={16} className="text-slate-500 shrink-0 mt-0.5" />
          <div>
            <strong>Quantum Simulation Environment:</strong> Qiskit 0.45.3 is isolated in the research environment (<code>research_revision/envs/qaoa_env</code>) to guarantee reproducibility without modifying the web server runtime. Genuine 20-seed QAOA results are displayed in the <strong>Benchmarks</strong> tab.
          </div>
        </div>
      )}
    </div>
  );
}
