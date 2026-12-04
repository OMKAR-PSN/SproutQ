import { useState, useEffect } from 'react';
import { BarChart2, ShieldCheck, AlertCircle, RefreshCw, Layers, Award } from 'lucide-react';
import { api } from '../utils/api';
import BenchmarkChart from '../components/BenchmarkChart';

export default function BenchmarkScreen() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchBenchmarks = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getBenchmarks();
      setData(res);
    } catch (err) {
      console.warn('Could not fetch real benchmarks, using defaults:', err);
      setError(err.message || 'Failed to load benchmarks from API');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBenchmarks();
  }, []);

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <BarChart2 size={32} className="text-brand-600" />
            Empirical Benchmark View
          </h2>
          <p className="text-gray-500 mt-1">
            Empirical performance of Classical LP, Exact Binary, Capacity-Constrained Binary, and 20-Seed QAOA.
          </p>
        </div>

        <button
          onClick={fetchBenchmarks}
          disabled={loading}
          className="btn-outline flex items-center gap-2 self-start sm:self-auto text-sm px-4 py-2"
        >
          <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
          Refresh Data
        </button>
      </div>

      {error && (
        <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl text-amber-800 flex items-center gap-3">
          <AlertCircle size={20} className="shrink-0 text-amber-600" />
          <div className="text-sm">
            <strong>Backend Connection:</strong> {error}. Showing verified default empirical benchmarks.
          </div>
        </div>
      )}

      {/* Main Benchmark Display */}
      <div className="card">
        <BenchmarkChart
          data={data?.benchmark_data}
          qaoaCampaign={data?.empirical_qaoa_campaign}
          isLoading={loading}
        />
      </div>

      {/* Explanatory Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card bg-emerald-50 border-emerald-200">
          <h3 className="font-bold text-emerald-900 text-lg mb-2 flex items-center gap-2">
            <Layers size={20} className="text-emerald-700" />
            Model Formulation Distinctions
          </h3>
          <ul className="space-y-2 text-sm text-emerald-950">
            <li>
              <strong className="text-emerald-800">Continuous LP (~11,288 Score):</strong> Models continuous food mass flow (<em>x<sub>ij</sub></em> in kg) across sources, NGOs, and vehicle capacities with shelf-life urgency multipliers. Solves in ~4 ms.
            </li>
            <li>
              <strong className="text-emerald-800">Capacity-Constrained Binary (99.67 Score):</strong> Assigns indivisible whole batches while strictly enforcing recipient storage capacities (e.g. 220 kg limit at NGO_PUN_01).
            </li>
            <li>
              <strong className="text-emerald-800">Binary Baseline QUBO (100.97 Score):</strong> Assigns each source to at most one NGO (source exclusivity) but lacks recipient capacity limits, routing all 535 kg to a single NGO.
            </li>
          </ul>
        </div>

        <div className="card bg-amber-50 border-amber-200">
          <h3 className="font-bold text-amber-900 text-lg mb-2 flex items-center gap-2">
            <Award size={20} className="text-amber-700" />
            QAOA Simulation Findings (15 Qubits)
          </h3>
          <ul className="space-y-2 text-sm text-amber-950">
            <li>
              <strong className="text-amber-800">Optimum Extraction (65% Hit Rate):</strong> With objective-based candidate extraction (cutoff 10⁻⁶), genuine simulated QAOA returned the global optimum in 13 of 20 random seeds.
            </li>
            <li>
              <strong className="text-amber-800">Most-Probable Decoding (0% Hit Rate):</strong> Due to low probability concentration (1.24 × 10⁻⁵ peak), raw sampling alone never sampled the optimum, demonstrating the essential role of classical postprocessing.
            </li>
            <li>
              <strong className="text-amber-800">Feasible Subspace (8.17% Mean):</strong> The source-exclusivity constraint subspace represents 8.17% of total probability under the quadratic penalty P = 373.31.
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
}
