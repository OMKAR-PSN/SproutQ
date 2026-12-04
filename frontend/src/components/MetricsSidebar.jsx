import { Activity, Clock, Target, TrendingUp, Package } from 'lucide-react';

function Metric({ icon: Icon, label, value, color = 'brand' }) {
  const textColor = color === 'forest' ? 'text-forest-700' : 'text-brand-700';
  const bgColor   = color === 'forest' ? 'bg-forest-50' : 'bg-brand-50';
  return (
    <div className={`metric-card ${bgColor}`}>
      <div className={`flex justify-center mb-2 ${textColor}`}>
        <Icon size={24} />
      </div>
      <div className={`text-2xl font-bold ${textColor}`}>{value ?? '—'}</div>
      <div className="text-sm text-gray-500 mt-1 font-medium">{label}</div>
    </div>
  );
}

export default function MetricsSidebar({ classicalResult, quantumResult }) {
  if (!classicalResult && !quantumResult) return null;

  return (
    <div className="space-y-6">
      {/* Classical */}
      {classicalResult && (
        <div>
          <h3 className="text-lg font-bold text-forest-700 mb-3 flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-forest-600 inline-block" />
            {classicalResult.solver?.includes('binary') ? 'Classical Binary' : 'Continuous LP'}
          </h3>
          <div className="grid grid-cols-2 gap-3">
            <Metric
              icon={TrendingUp}
              label="Objective"
              value={classicalResult.objective_value?.toFixed(1)}
              color="forest"
            />
            <Metric
              icon={Clock}
              label="Runtime"
              value={classicalResult.runtime_sec != null ? `${classicalResult.runtime_sec.toFixed(3)}s` : null}
              color="forest"
            />
            <Metric
              icon={Target}
              label="Demand Satisfied"
              value={classicalResult.demand_satisfaction_pct != null
                ? `${classicalResult.demand_satisfaction_pct}%` : null}
              color="forest"
            />
            <Metric
              icon={Package}
              label="Supply Used"
              value={classicalResult.supply_utilization_pct != null
                ? `${classicalResult.supply_utilization_pct}%` : null}
              color="forest"
            />
          </div>
          <div className="text-sm text-gray-500 mt-2 font-medium text-center">
            {classicalResult.assignments?.length ?? 0} shipments · {classicalResult.total_shipped_kg} kg total
          </div>
        </div>
      )}

      {/* Quantum */}
      {quantumResult && (
        <div>
          <h3 className="text-lg font-bold text-brand-700 mb-3 flex items-center gap-2">
            <span className="w-3 h-3 rounded-full bg-brand-600 inline-block" />
            QAOA (Quantum)
          </h3>
          <div className="grid grid-cols-2 gap-3">
            <Metric
              icon={TrendingUp}
              label="Objective"
              value={quantumResult.objective_value?.toFixed(1)}
              color="brand"
            />
            <Metric
              icon={Clock}
              label="Runtime"
              value={quantumResult.objective_value != null && quantumResult.runtime_sec != null ? `${quantumResult.runtime_sec.toFixed(2)}s` : null}
              color="brand"
            />
            <Metric
              icon={Activity}
              label="Qubits Used"
              value={quantumResult.n_qubits}
              color="brand"
            />
            <Metric
              icon={Package}
              label="Assignments"
              value={quantumResult.assignments?.length ?? 0}
              color="brand"
            />
          </div>
        </div>
      )}
    </div>
  );
}
