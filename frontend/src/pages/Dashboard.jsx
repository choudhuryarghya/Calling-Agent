import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { 
  Users, 
  PhoneCall, 
  CheckCircle, 
  Clock,
  ArrowUpRight,
  ArrowDownLeft,
  AlertCircle
} from 'lucide-react';

const StatCard = ({ title, value, icon: Icon, color, subtext }) => (
  <div className="frostrek-card">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-slate-400 text-sm font-medium">{title}</p>
        <h3 className="text-3xl font-bold mt-2">{value}</h3>
        <p className="text-slate-500 text-xs mt-1">{subtext}</p>
      </div>
      <div className={`p-3 rounded-lg ${color} bg-opacity-10`}>
        <Icon className={color.replace('bg-', 'text-')} size={24} />
      </div>
    </div>
  </div>
);

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [activeCalls, setActiveCalls] = useState([]);
  const [recentCalls, setRecentCalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, activeRes, recentRes] = await Promise.all([
          axios.get('/api/dashboard/stats'),
          axios.get('/api/dashboard/active'),
          axios.get('/api/dashboard/calls?limit=5')
        ]);
        setStats(statsRes.data);
        setActiveCalls(activeRes.data);
        setRecentCalls(recentRes.data.calls);
        setError(null);
      } catch (err) {
        console.error("Error fetching dashboard data:", err);
        setError("Could not connect to the backend server. Please ensure the FastAPI server is running.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 5000); // Refresh every 5s
    return () => clearInterval(interval);
  }, []);

  if (loading && !stats) return (
    <div className="flex flex-col items-center justify-center py-20 animate-pulse">
      <div className="bg-slate-800 h-8 w-64 rounded-lg mb-4"></div>
      <div className="bg-slate-800 h-4 w-48 rounded-lg"></div>
    </div>
  );

  if (error && !stats) return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <div className="bg-red-500/10 text-red-500 p-4 rounded-full mb-4">
        <AlertCircle size={32} />
      </div>
      <h3 className="text-xl font-bold text-red-400">Connection Error</h3>
      <p className="text-slate-400 mt-2 max-w-md">{error}</p>
      <button 
        onClick={() => { setLoading(true); window.location.reload(); }}
        className="mt-6 px-6 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-sm transition-all"
      >
        Retry Connection
      </button>
    </div>
  );

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Welcome back, Akash</h1>
        <p className="text-slate-400 mt-1">Here's what's happening with Nova today.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard 
          title="Total Calls" 
          value={stats?.total_calls || 0} 
          icon={PhoneCall} 
          color="bg-blue-500" 
          subtext={`${stats?.inbound_calls || 0} Inbound | ${stats?.outbound_calls || 0} Outbound`}
        />
        <StatCard 
          title="Leads Captured" 
          value={stats?.total_leads || 0} 
          icon={Users} 
          color="bg-emerald-500" 
          subtext="Potential customers"
        />
        <StatCard 
          title="Active Now" 
          value={stats?.active_calls || 0} 
          icon={Clock} 
          color="bg-amber-500" 
          subtext="Calls in progress"
        />
        <StatCard 
          title="Pending Callbacks" 
          value={stats?.pending_callbacks || 0} 
          icon={CheckCircle} 
          color="bg-purple-500" 
          subtext="Follow-ups requested"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Active Calls */}
        <div className="lg:col-span-2 space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold">Active Calls</h2>
            <span className="flex items-center text-emerald-400 text-sm animate-pulse">
              <span className="w-2 h-2 bg-emerald-400 rounded-full mr-2"></span>
              Live
            </span>
          </div>
          
          <div className="space-y-4">
            {activeCalls.length === 0 ? (
              <div className="frostrek-card text-center py-12 text-slate-500">
                No calls currently active.
              </div>
            ) : (
              activeCalls.map(call => (
                <div key={call.id} className="frostrek-card border-l-4 border-l-blue-500">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <p className="font-bold text-lg">{call.caller_number}</p>
                      <p className="text-xs text-slate-500 uppercase tracking-wider">{call.direction}</p>
                    </div>
                    <span className="text-xs bg-blue-500/10 text-blue-400 px-2 py-1 rounded">
                      In Progress
                    </span>
                  </div>
                  <div className="bg-slate-900/50 rounded-lg p-4 h-32 overflow-y-auto text-sm text-slate-300">
                    {call.conversation_history.length === 0 ? (
                      <p className="italic text-slate-500">Starting conversation...</p>
                    ) : (
                      call.conversation_history.slice(-3).map((msg, i) => (
                        <p key={i} className="mb-2">
                          <span className={`${msg.role === 'user' ? 'text-blue-400' : 'text-emerald-400'} font-medium`}>
                            {msg.role === 'user' ? 'Customer: ' : 'Nova: '}
                          </span>
                          {msg.content}
                        </p>
                      ))
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Recent Activity */}
        <div className="space-y-6">
          <h2 className="text-xl font-bold">Recent Activity</h2>
          <div className="frostrek-card !p-0 overflow-hidden">
            {recentCalls.map((call, i) => (
              <div 
                key={call.id} 
                className={`p-4 flex items-center justify-between ${i !== recentCalls.length - 1 ? 'border-b border-slate-700' : ''}`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`p-2 rounded-full ${call.direction === 'inbound' ? 'bg-emerald-500/10 text-emerald-500' : 'bg-blue-500/10 text-blue-500'}`}>
                    {call.direction === 'inbound' ? <ArrowDownLeft size={16} /> : <ArrowUpRight size={16} />}
                  </div>
                  <div>
                    <p className="text-sm font-medium">{call.caller_number}</p>
                    <p className="text-xs text-slate-500">{new Date(call.created_at).toLocaleTimeString()}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-xs font-medium text-slate-300 capitalize">{call.outcome || 'No outcome'}</p>
                  <p className="text-[10px] text-slate-500">{call.duration_seconds || 0}s duration</p>
                </div>
              </div>
            ))}
            {recentCalls.length === 0 && (
              <div className="p-8 text-center text-slate-500 text-sm">No recent calls.</div>
            )}
          </div>
          <Link to="/logs" className="block text-center text-blue-400 text-sm hover:underline">
            View all logs →
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
