import { BarChart2 } from 'lucide-react';
import BenchmarkChart from '../components/BenchmarkChart';

export default function BenchmarkScreen({ benchmarkData }) {
  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
          <BarChart2 size={32} className="text-brand-600" />
          Benchmark View
        </h2>
        <p className="text-gray-500 mt-1">
          Performance of Classical ILP vs QAOA across instance sizes.
        </p>
      </div>

      <div className="card">
        <BenchmarkChart data={benchmarkData ?? null} />
      </div>

      {/* How to read */}
      <div className="card bg-forest-50 border-forest-200">
        <h3 className="font-bold text-forest-800 text-lg mb-3">How to read these charts</h3>
        <ul className="space-y-2 text-gray-700">
          <li>
            <strong className="text-forest-700">Runtime chart:</strong> Classical ILP solves
            in milliseconds even at larger sizes. QAOA simulation grows quickly — but on real
            quantum hardware, it scales polynomially with circuit depth, not exponentially.
          </li>
          <li>
            <strong className="text-brand-700">Objective chart:</strong> The brute-force exact
            binary optimum (grey) is the ground truth. QAOA (orange dashed) approaches it at
            small qubit counts. Classical ILP (green) solves a richer continuous formulation
            and typically achieves higher objective values.
          </li>
        </ul>
      </div>
    </div>
  );
}
