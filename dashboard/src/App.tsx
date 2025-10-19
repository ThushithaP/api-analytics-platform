import { useState } from 'react';
import { FiActivity, FiClock, FiTrendingUp, FiAlertCircle } from 'react-icons/fi'; // lightweight icons
import Header from '@/components/layout/Header';
import StatsCard from '@/components/ui/StatsCard';
import RequestVolumeChart from '@/components/charts/RequestVolumeChart';
import ErrorRateChart from '@/components/charts/ErrorRateChart';
import LatencyChart from '@/components/charts/LatencyChart';
import EndpointsTable from '@/components/ui/EndpointsTable';
import {
  useDashboardSummary,
  useRequestVolume,
  useErrorRate,
  useLatencyStats,
  useTopEndpoints,
} from '@/hooks/useMetrics';

function App() {
  const [timeRange, setTimeRange] = useState(24);
  const refreshInterval = 30000; // 30 seconds

  const { data: summary, refetch: refetchSummary } = useDashboardSummary(timeRange, refreshInterval);
  const { data: volume } = useRequestVolume(6, '5m', refreshInterval);
  const { data: errors } = useErrorRate(timeRange, refreshInterval);
  const { data: latency } = useLatencyStats(1, refreshInterval);
  const { data: topEndpoints } = useTopEndpoints('slowest', 10, timeRange, refreshInterval);

  const handleRefresh = () => {
    refetchSummary();
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors">
      <Header onRefresh={handleRefresh} lastUpdated={summary?.last_updated} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Time Range Selector */}
        <div className="mb-6 flex items-center gap-2">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">Time Range:</span>
          {[1, 6, 24, 168].map((hours) => (
            <button
              key={hours}
              onClick={() => setTimeRange(hours)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                timeRange === hours
                  ? 'bg-blue-500 text-white'
                  : 'bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
            >
              {hours === 1 ? '1 Hour' : hours === 168 ? '7 Days' : `${hours} Hours`}
            </button>
          ))}
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatsCard
            title="Total Requests"
            value={summary?.total_requests.toLocaleString() || '0'}
            subtitle={summary?.time_range}
            icon={FiActivity}
            color="blue"
          />
          <StatsCard
            title="Average Latency"
            value={`${summary?.avg_latency.toFixed(2) || '0'} ms`}
            subtitle="Response time"
            icon={FiClock}
            color="purple"
          />
          <StatsCard
            title="Success Rate"
            value={`${summary?.success_rate.toFixed(1) || '0'}%`}
            subtitle={`${summary?.unique_endpoints || 0} endpoints`}
            icon={FiTrendingUp}
            color="green"
          />
          <StatsCard
            title="Error Rate"
            value={`${summary?.error_rate.toFixed(1) || '0'}%`}
            subtitle="4xx and 5xx responses"
            icon={FiAlertCircle}
            color={summary && summary.error_rate > 5 ? 'red' : 'yellow'}
          />
        </div>

        {/* Charts Row 1 */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <RequestVolumeChart data={volume?.time_series || []} loading={!volume} />
          <ErrorRateChart data={errors?.by_status_category || {}} loading={!errors} />
        </div>

        {/* Charts Row 2 */}
        <div className="mb-8">
          <LatencyChart
            data={latency?.overall || { avg: 0, min: 0, max: 0, p50: 0, p95: 0, p99: 0 }}
            loading={!latency}
          />
        </div>

        {/* Top Endpoints Table */}
        <EndpointsTable
          endpoints={topEndpoints?.endpoints || []}
          loading={!topEndpoints}
          title="Top 10 Slowest Endpoints"
        />
      </main>

      {/* Footer */}
      <footer className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-500 dark:text-gray-400">
            API Analytics Platform · Real-time monitoring and performance insights
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
