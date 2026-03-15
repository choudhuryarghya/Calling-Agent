import { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Search, 
  Filter, 
  Download, 
  Eye, 
  ArrowDownLeft, 
  ArrowUpRight,
  Clock,
  X 
} from 'lucide-react';

const CallLogs = () => {
  const [calls, setCalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCall, setSelectedCall] = useState(null);
  const [filters, setFilters] = useState({
    direction: '',
    status: ''
  });

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const { direction, status } = filters;
      let url = '/api/dashboard/calls?limit=50';
      if (direction) url += `&direction=${direction}`;
      if (status) url += `&status=${status}`;
      
      const res = await axios.get(url);
      setCalls(res.data.calls);
    } catch (err) {
      console.error("Error fetching logs:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [filters]);

  const viewTranscript = async (id) => {
    try {
      const res = await axios.get(`/api/dashboard/calls/${id}`);
      setSelectedCall(res.data);
    } catch (err) {
      console.error("Error fetching transcript:", err);
    }
  };

  const exportCSV = () => {
    // Basic CSV export logic
    const headers = "Date,Number,Direction,Duration,Status,Outcome\n";
    const rows = calls.map(c => 
      `${new Date(c.created_at).toLocaleString()},${c.caller_number},${c.direction},${c.duration_seconds},${c.status},${c.outcome || ''}`
    ).join("\n");
    
    const blob = new Blob([headers + rows], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `frostrek-calls-${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">Call Logs</h1>
          <p className="text-slate-400 mt-1">Full history of all inbound and outbound interactions.</p>
        </div>
        <button 
          onClick={exportCSV}
          className="flex items-center justify-center space-x-2 bg-slate-800 hover:bg-slate-700 text-white font-medium py-2 px-4 rounded-lg transition-all"
        >
          <Download size={18} />
          <span>Export CSV</span>
        </button>
      </div>

      {/* Filters */}
      <div className="frostrek-card flex flex-wrap items-center gap-4 py-4">
        <div className="flex-1 min-w-[200px] relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" size={18} />
          <input 
            type="text" 
            placeholder="Search by number..."
            className="w-full bg-slate-900 border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div className="flex items-center space-x-2">
          <Filter size={16} className="text-slate-500" />
          <select 
            value={filters.direction}
            onChange={(e) => setFilters({...filters, direction: e.target.value})}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm outline-none"
          >
            <option value="">All Directions</option>
            <option value="inbound">Inbound</option>
            <option value="outbound">Outbound</option>
          </select>
          <select 
            value={filters.status}
            onChange={(e) => setFilters({...filters, status: e.target.value})}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-sm outline-none"
          >
            <option value="">All Statuses</option>
            <option value="completed">Completed</option>
            <option value="missed">Missed</option>
            <option value="active">Active</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="frostrek-card !p-0 overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-slate-800 text-slate-400 text-[10px] uppercase tracking-wider">
              <th className="px-6 py-4 font-semibold">Caller Number</th>
              <th className="px-6 py-4 font-semibold">Direction</th>
              <th className="px-6 py-4 font-semibold">Duration</th>
              <th className="px-6 py-4 font-semibold">Status</th>
              <th className="px-6 py-4 font-semibold">Date</th>
              <th className="px-6 py-4 font-semibold text-right">Transcript</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {loading ? (
              <tr><td colSpan="6" className="px-6 py-12 text-center text-slate-500">Loading logs...</td></tr>
            ) : calls.map(call => (
              <tr key={call.id} className="hover:bg-slate-800/30 transition-colors group">
                <td className="px-6 py-4 text-sm font-medium">{call.caller_number}</td>
                <td className="px-6 py-4">
                  <div className="flex items-center space-x-2">
                    <span className={call.direction === 'inbound' ? 'text-emerald-500' : 'text-blue-500'}>
                      {call.direction === 'inbound' ? <ArrowDownLeft size={14} /> : <ArrowUpRight size={14} />}
                    </span>
                    <span className="text-xs capitalize text-slate-400">{call.direction}</span>
                  </div>
                </td>
                <td className="px-6 py-4 text-xs font-mono text-slate-400">
                  {call.duration_seconds ? `${Math.floor(call.duration_seconds / 60)}m ${Math.floor(call.duration_seconds % 60)}s` : '--'}
                </td>
                <td className="px-6 py-4">
                  <span className={`text-[10px] font-bold px-2 py-1 rounded-full uppercase ${
                    call.status === 'completed' ? 'bg-emerald-500/10 text-emerald-500' : 'bg-red-500/10 text-red-500'
                  }`}>
                    {call.status}
                  </span>
                </td>
                <td className="px-6 py-4 text-xs text-slate-400">
                  {new Date(call.created_at).toLocaleString()}
                </td>
                <td className="px-6 py-4 text-right">
                  <button 
                    onClick={() => viewTranscript(call.id)}
                    className="p-2 rounded-lg hover:bg-slate-700 text-slate-400 hover:text-white transition-all"
                  >
                    <Eye size={18} />
                  </button>
                </td>
              </tr>
            ))}
            {!loading && calls.length === 0 && (
              <tr><td colSpan="6" className="px-6 py-12 text-center text-slate-500">No logs found.</td></tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Transcript Modal */}
      {selectedCall && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl max-h-[80vh] flex flex-col shadow-2xl">
            <div className="p-6 border-b border-slate-800 flex items-center justify-between">
              <div>
                <h3 className="text-xl font-bold">{selectedCall.caller_number}</h3>
                <p className="text-xs text-slate-500 mt-1">
                  {new Date(selectedCall.created_at).toLocaleString()} • {selectedCall.outcome || 'No outcome summary'}
                </p>
              </div>
              <button 
                onClick={() => setSelectedCall(null)}
                className="p-2 rounded-full hover:bg-slate-800 text-slate-400 hover:text-white"
              >
                <X size={20} />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-slate-950/30">
              {Array.isArray(selectedCall.transcript) ? (
                selectedCall.transcript.map((msg, i) => (
                  <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-[80%] p-3 rounded-2xl ${
                      msg.role === 'user' 
                        ? 'bg-blue-600 text-white rounded-tr-none' 
                        : 'bg-slate-800 text-slate-200 rounded-tl-none border border-slate-700'
                    }`}>
                      <p className="text-sm">{msg.content}</p>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-10">
                  <Clock className="mx-auto text-slate-700 mb-2" size={32} />
                  <p className="text-slate-500 italic">No detailed transcript available for this call.</p>
                </div>
              )}
            </div>
            <div className="p-4 border-t border-slate-800 bg-slate-900 rounded-b-2xl">
              <button 
                onClick={() => setSelectedCall(null)}
                className="w-full bg-slate-800 hover:bg-slate-700 text-white font-medium py-2 rounded-lg"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CallLogs;
