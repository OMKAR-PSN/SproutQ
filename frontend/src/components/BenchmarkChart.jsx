import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer
} from 'recharts';

// ── Placeholder data — replace with real benchmark JSON once available ──────
// Each entry: { label, classical_rt, qaoa_rt, classical_obj, qaoa_obj, exact_obj }
const PLACEHOLDER_DATA = [
  { label: '3×3',  classical_rt: 0.012, qaoa_rt: 3.4,  classical_obj: 540,  qaoa_obj: 490,  exact_obj: 510  },
  { label: '4×4',  classical_rt: 0.018, qaoa_rt: 7.1,  classical_obj: 820,  qaoa_obj: 740,  exact_obj: 800  },
  { label: '4×5',  classical_rt: 0.025, qaoa_rt: 12.3, classical_obj: 1020, qaoa_obj: 910,  exact_obj: 990  },
  { label: '5×5',  classical_rt: 0.030, qaoa_rt: 22.0, classical_obj: 1280, qaoa_obj: 1110, exact_obj: 1240 },
];

const ORANGE = '#ea580c';
const GREEN  = '#16a34a';
const GRAY   = '#6b7280';

export default function BenchmarkChart({ data }) {
  const chartData = data ?? PLACEHOLDER_DATA;
  const isPlaceholder = !data;

  return (
    <div className="space-y-8">
      {isPlaceholder && (
        <div className="p-3 bg-amber-50 border border-amber-300 rounded-xl text-amber-800 font-medium text-center">
          ⚠️ Placeholder benchmark data — replace with real benchmark JSON from team runs.
        </div>
      )}

      {/* Runtime chart */}
      <div>
        <h3 className="text-xl font-bold text-gray-800 mb-4">Solver Runtime (seconds)</h3>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#fed7aa" />
            <XAxis dataKey="label" tick={{ fontSize: 15, fontWeight: 600 }} />
            <YAxis tick={{ fontSize: 14 }} unit="s" />
            <Tooltip
              contentStyle={{ borderRadius: 12, borderColor: '#fdba74', fontSize: 15 }}
              formatter={(v) => [`${v.toFixed(3)}s`]}
            />
            <Legend wrapperStyle={{ fontSize: 16 }} />
            <Bar dataKey="classical_rt" name="Classical ILP" fill={GREEN}  radius={[6,6,0,0]} />
            <Bar dataKey="qaoa_rt"      name="QAOA"          fill={ORANGE} radius={[6,6,0,0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Objective value chart */}
      <div>
        <h3 className="text-xl font-bold text-gray-800 mb-4">Objective Value by Instance Size</h3>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#fed7aa" />
            <XAxis dataKey="label" tick={{ fontSize: 15, fontWeight: 600 }} />
            <YAxis tick={{ fontSize: 14 }} />
            <Tooltip
              contentStyle={{ borderRadius: 12, borderColor: '#fdba74', fontSize: 15 }}
            />
            <Legend wrapperStyle={{ fontSize: 16 }} />
            <Line
              type="monotone" dataKey="classical_obj" name="Classical ILP"
              stroke={GREEN}  strokeWidth={3} dot={{ r: 6 }}
            />
            <Line
              type="monotone" dataKey="qaoa_obj"      name="QAOA"
              stroke={ORANGE} strokeWidth={3} dot={{ r: 6 }} strokeDasharray="6 3"
            />
            <Line
              type="monotone" dataKey="exact_obj"     name="Exact Brute-force"
              stroke={GRAY}   strokeWidth={2} dot={{ r: 5 }} strokeDasharray="3 3"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
