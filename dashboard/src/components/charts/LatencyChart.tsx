import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import type { LatencyStats } from '@/types';

interface LatencyChartProps {
  data: LatencyStats;
  loading?: boolean;
}

export default function LatencyChart({ data, loading }: LatencyChartProps) {
  const chartData = [
    { name: 'Min', value: data.min, fill: '#10b981' },
    { name: 'P50', value: data.p50, fill: '#3b82f6' },
    { name: 'Avg', value: data.avg, fill: '#6366f1' },
    { name: 'P95', value: data.p95, fill: '#f59e0b' },
    { name: 'P99', value: data.p99, fill: '#ef4444' },
    { name: 'Max', value: data.max, fill: '#dc2626' },
  ];

  if (loading) {
    return (
      <div className="h-[300px] flex items-center justify-center">
        <div className="animate-pulse text-gray-500">Loading...</div>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
        Latency Distribution (ms)
      </h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" opacity={0.1} />
          <XAxis
            dataKey="name"
            stroke="#9ca3af"
            fontSize={12}
            tickLine={false}
          />
          <YAxis
            stroke="#9ca3af"
            fontSize={12}
            tickLine={false}
            axisLine={false}
            label={{ value: 'Latency (ms)', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#1f2937',
              border: 'none',
              borderRadius: '8px',
              color: '#fff',
            }}
            formatter={(value: number) => [`${value.toFixed(2)} ms`, 'Latency']}
          />
          <Bar dataKey="value" radius={[8, 8, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}