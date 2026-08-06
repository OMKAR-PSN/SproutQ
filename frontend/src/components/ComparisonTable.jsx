import { CheckCircle, XCircle, Cpu, Atom, Search } from 'lucide-react';

function Gap({ pct }) {
  const good = pct !== null && pct !== undefined && Math.abs(pct) < 5;
  return (
    <span className={`font-bold ${good ? 'text-forest-600' : 'text-brand-600'}`}>
      {pct != null ? `${pct.toFixed(2)}%` : '—'}
    </span>
  );
}

function Row({ label, classical, quantum, exact }) {
  return (
    <tr className="border-b border-orange-100 hover:bg-orange-50 transition-colors">
      <td className="py-3 px-4 font-semibold text-gray-700">{label}</td>
      <td className="py-3 px-4 text-center text-forest-700 font-medium">{classical}</td>
      <td className="py-3 px-4 text-center text-brand-700 font-medium">{quantum}</td>
      {exact !== undefined && (
        <td className="py-3 px-4 text-center text-gray-600 font-medium">{exact}</td>
      )}
    </tr>
  );
}

export default function ComparisonTable({ classicalResult, quantumResult, compareResult }) {
  if (!classicalResult && !quantumResult && !compareResult) return null;

  const c  = compareResult?.classical_ilp  ?? classicalResult;
  const q  = compareResult?.qaoa           ?? quantumResult;
  const ex = compareResult?.exact_binary;
  const cmp = compareResult?.comparison;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-base">
        <thead>
          <tr className="bg-brand-50 border-b-2 border-brand-200">
            <th className="py-3 px-4 text-left text-gray-600 font-bold">Metric</th>
            <th className="py-3 px-4 text-center text-forest-700 font-bold">
              <span style={{ display:'inline-flex', alignItems:'center', gap:6 }}>
                <Cpu size={14} className="text-forest-600" /> Classical ILP
              </span>
            </th>
            <th className="py-3 px-4 text-center text-brand-700 font-bold">
              <span style={{ display:'inline-flex', alignItems:'center', gap:6 }}>
                <Atom size={14} className="text-brand-600" /> QAOA
              </span>
            </th>
            {ex && (
              <th className="py-3 px-4 text-center text-gray-600 font-bold">
                <span style={{ display:'inline-flex', alignItems:'center', gap:6 }}>
                  <Search size={14} className="text-gray-500" /> Exact Brute-force
                </span>
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          <Row
            label="Objective Value"
            classical={c?.objective_value?.toFixed(2) ?? '—'}
            quantum={q?.objective_value?.toFixed(2) ?? '—'}
            exact={ex?.objective_value?.toFixed(2)}
          />
          <Row
            label="Runtime (s)"
            classical={c?.runtime_sec?.toFixed(4) ?? '—'}
            quantum={q?.runtime_sec?.toFixed(4) ?? '—'}
            exact={ex?.runtime_sec?.toFixed(4)}
          />
          <Row
            label="Assignments"
            classical={c?.assignments?.length ?? '—'}
            quantum={q?.assignments?.length ?? '—'}
            exact={ex ? Object.values(ex.assignment ?? {}).filter(v => v === 1).length : undefined}
          />
          {c?.demand_satisfaction_pct != null && (
            <Row
              label="Demand Satisfied"
              classical={`${c.demand_satisfaction_pct}%`}
              quantum="—"
              exact={undefined}
            />
          )}
        </tbody>
      </table>

      {/* Optimality gap callout */}
      {cmp?.optimality_gap_pct != null && (
        <div className="mt-5 p-4 rounded-xl bg-orange-50 border border-orange-200 flex items-center gap-3">
          {Math.abs(cmp.optimality_gap_pct) < 5 ? (
            <CheckCircle size={24} className="text-forest-600 shrink-0" />
          ) : (
            <XCircle size={24} className="text-brand-600 shrink-0" />
          )}
          <div>
            <span className="font-bold text-gray-800">Optimality Gap (QAOA vs Exact): </span>
            <Gap pct={cmp.optimality_gap_pct} />
            <span className="ml-3 text-gray-500 text-sm">
              ({compareResult.n_qubits} qubits used)
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
