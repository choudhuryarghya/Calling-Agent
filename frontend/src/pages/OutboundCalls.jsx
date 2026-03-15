import { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  PhoneCall, 
  Upload, 
  Calendar, 
  Trash2, 
  Play,
  FileText,
  AlertCircle 
} from 'lucide-react';

const OutboundCalls = () => {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [notes, setNotes] = useState('');
  const [scheduledTime, setScheduledTime] = useState('');
  const [queue, setQueue] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState(null);

  const fetchQueue = async () => {
    try {
      const res = await axios.get('/api/call/outbound/queue');
      setQueue(res.data);
    } catch (err) {
      console.error("Error fetching queue:", err);
    }
  };

  useEffect(() => {
    fetchQueue();
    const interval = setInterval(fetchQueue, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleSingleCall = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage(null);
    try {
      await axios.post('/api/call/outbound', {
        phone_number: phoneNumber,
        notes,
        scheduled_at: scheduledTime || null
      });
      setMessage({ type: 'success', text: `Call queued for ${phoneNumber}` });
      setPhoneNumber('');
      setNotes('');
      setScheduledTime('');
      fetchQueue();
    } catch (err) {
      setMessage({ type: 'error', text: "Failed to initiate call." });
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setLoading(true);
    try {
      const res = await axios.post('/api/call/outbound/bulk', formData);
      setMessage({ type: 'success', text: `Successfully parsed ${res.data.queued} numbers.` });
      fetchQueue();
    } catch (err) {
      setMessage({ type: 'error', text: "Failed to upload CSV." });
    } finally {
      setLoading(false);
    }
  };

  const handleCallAll = async () => {
    if (!window.confirm("Start calling all pending numbers in queue?")) return;
    setLoading(true);
    try {
      await axios.post('/api/call/outbound/call-all');
      setMessage({ type: 'success', text: "Bulk calling initiated." });
      fetchQueue();
    } catch (err) {
      setMessage({ type: 'error', text: "Failed to start bulk calls." });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold">Outbound Calls</h1>
        <p className="text-slate-400 mt-1">Initiate calls or manage the outbound queue.</p>
      </div>

      {message && (
        <div className={`p-4 rounded-lg flex items-center space-x-3 ${message.type === 'success' ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20' : 'bg-red-500/10 text-red-400 border border-red-500/20'}`}>
          {message.type === 'success' ? <CheckCircle size={18} /> : <AlertCircle size={18} />}
          <span className="text-sm font-medium">{message.text}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Single Call Form */}
        <div className="frostrek-card">
          <div className="flex items-center space-x-2 mb-6">
            <PhoneCall className="text-blue-500" size={20} />
            <h2 className="text-lg font-bold">New Call</h2>
          </div>
          <form onSubmit={handleSingleCall} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Phone Number</label>
              <input 
                type="text" 
                placeholder="+1234567890"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
                required
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Notes (for Nova)</label>
              <textarea 
                placeholder="Mention specific product interest..."
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm focus:ring-2 focus:ring-blue-500 outline-none h-24"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-1">Schedule (Optional)</label>
              <input 
                type="datetime-local" 
                value={scheduledTime}
                onChange={(e) => setScheduledTime(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
              />
            </div>
            <button 
              type="submit" 
              disabled={loading}
              className="w-full frostrek-btn-primary py-3 flex items-center justify-center space-x-2"
            >
              {loading ? "Processing..." : (scheduledTime ? "Schedule Call" : "Call Now")}
            </button>
          </form>
        </div>

        {/* Bulk Upload */}
        <div className="frostrek-card border-dashed border-2 border-slate-700 bg-transparent">
          <div className="flex flex-col items-center justify-center h-full text-center space-y-4 py-8">
            <div className="bg-slate-800 p-4 rounded-full">
              <Upload className="text-slate-400" size={32} />
            </div>
            <div>
              <h3 className="text-lg font-bold">Bulk Upload</h3>
              <p className="text-slate-500 text-sm max-w-xs mt-2">
                Upload a CSV with <code>phone_number</code> and optional <code>notes</code> columns.
              </p>
            </div>
            <label className="frostrek-btn-primary cursor-pointer px-8">
              Select CSV File
              <input type="file" accept=".csv" className="hidden" onChange={handleFileUpload} />
            </label>
          </div>
        </div>
      </div>

      {/* Outbound Queue Table */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold">Outbound Queue</h2>
          <button 
            onClick={handleCallAll}
            disabled={loading || queue.filter(e => e.status === 'pending').length === 0}
            className="flex items-center space-x-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-all"
          >
            <Play size={16} />
            <span>Call All Pending</span>
          </button>
        </div>

        <div className="frostrek-card !p-0 overflow-hidden">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-800 text-slate-400 text-[10px] uppercase tracking-wider">
                <th className="px-6 py-3 font-semibold">Number</th>
                <th className="px-6 py-3 font-semibold">Status</th>
                <th className="px-6 py-3 font-semibold">Created/Scheduled</th>
                <th className="px-6 py-3 font-semibold">Outcome</th>
                <th className="px-6 py-3 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700">
              {queue.map(entry => (
                <tr key={entry.id} className="hover:bg-slate-800/30 transition-colors">
                  <td className="px-6 py-4 text-sm font-medium">{entry.phone_number}</td>
                  <td className="px-6 py-4">
                    <span className={`text-[10px] font-bold px-2 py-1 rounded-full uppercase ${
                      entry.status === 'completed' ? 'bg-emerald-500/10 text-emerald-500' :
                      entry.status === 'calling' ? 'bg-blue-500/10 text-blue-500' :
                      entry.status === 'pending' ? 'bg-amber-500/10 text-amber-500' :
                      'bg-slate-700 text-slate-400'
                    }`}>
                      {entry.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-400">
                    {entry.scheduled_at ? new Date(entry.scheduled_at).toLocaleString() : 'Immediate'}
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-300 max-w-[150px] truncate">
                    {entry.outcome || '-'}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button className="text-slate-500 hover:text-red-400">
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
              {queue.length === 0 && (
                <tr>
                  <td colSpan="5" className="px-6 py-12 text-center text-slate-500 text-sm">
                    Queue is empty.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default OutboundCalls;
