import { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  PhoneForwarded, 
  Clock, 
  CheckCircle, 
  PhoneIncoming,
  RefreshCw,
  MoreVertical
} from 'lucide-react';

const CallbackQueue = () => {
  const [callbacks, setCallbacks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(null);

  const fetchCallbacks = async () => {
    try {
      const res = await axios.get('/api/callbacks');
      setCallbacks(res.data);
    } catch (err) {
      console.error("Error fetching callbacks:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCallbacks();
    const interval = setInterval(fetchCallbacks, 15000);
    return () => clearInterval(interval);
  }, []);

  const handleCallback = async (id) => {
    setActionLoading(id);
    try {
      await axios.post(`/api/callbacks/${id}/trigger`);
      alert("Callback call initiated!");
      fetchCallbacks();
    } catch (err) {
      alert("Failed to initiate callback.");
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Callback Queue</h1>
          <p className="text-slate-400 mt-1">Manage missed calls and scheduled follow-ups.</p>
        </div>
        <button 
          onClick={fetchCallbacks}
          className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-all"
        >
          <RefreshCw size={20} className={loading ? 'animate-spin' : ''} />
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {loading ? (
          <div className="text-center py-20 text-slate-500">Loading queue...</div>
        ) : callbacks.length === 0 ? (
          <div className="frostrek-card flex flex-col items-center justify-center py-20 text-center">
            <div className="bg-emerald-500/10 text-emerald-500 p-4 rounded-full mb-4">
              <CheckCircle size={32} />
            </div>
            <h3 className="text-lg font-bold">Queue is empty</h3>
            <p className="text-slate-500 text-sm mt-1">All missed calls have been addressed.</p>
          </div>
        ) : callbacks.map(cb => (
          <div key={cb.id} className={`frostrek-card flex items-center justify-between group ${
            cb.status === 'pending' ? 'border-l-4 border-l-amber-500' : 
            cb.status === 'calling' ? 'border-l-4 border-l-blue-500' : 
            'border-l-4 border-l-slate-700 opacity-60'
          }`}>
            <div className="flex items-center space-x-6">
              <div className="bg-slate-800 p-3 rounded-lg">
                <PhoneIncoming className={cb.status === 'pending' ? 'text-amber-500' : 'text-slate-500'} size={24} />
              </div>
              <div>
                <h3 className="text-lg font-bold">{cb.caller_number}</h3>
                <div className="flex items-center space-x-3 mt-1">
                  <span className="flex items-center text-xs text-slate-500">
                    <Clock size={12} className="mr-1" />
                    Missed {new Date(cb.missed_at).toLocaleString()}
                  </span>
                  <span className={`text-[10px] font-bold px-2 py-0.5 rounded uppercase ${
                    cb.status === 'pending' ? 'bg-amber-500/10 text-amber-500' :
                    cb.status === 'calling' ? 'bg-blue-500/10 text-blue-500' :
                    'bg-slate-700 text-slate-400'
                  }`}>
                    {cb.status}
                  </span>
                </div>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <div className="text-right mr-4 hidden md:block">
                <p className="text-xs text-slate-500">Scheduled for</p>
                <p className="text-sm font-medium">{cb.callback_time || 'ASAP'}</p>
              </div>
              {cb.status !== 'resolved' && (
                <button 
                  onClick={() => handleCallback(cb.id)}
                  disabled={actionLoading === cb.id}
                  className="flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition-all active:scale-95 disabled:opacity-50"
                >
                  <PhoneForwarded size={16} />
                  <span>{actionLoading === cb.id ? "Calling..." : "Call Back"}</span>
                </button>
              )}
              <button className="p-2 text-slate-500 hover:text-white">
                <MoreVertical size={20} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default CallbackQueue;
