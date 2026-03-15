import { useState } from 'react';
import { 
  Building2, 
  Mic2, 
  Clock, 
  Webhook, 
  Copy, 
  Check,
  Save,
  Globe
} from 'lucide-react';

const SettingsPage = () => {
  const [copied, setCopied] = useState(false);
  const webhookUrl = "https://your-ngrok-url.ngrok.io/webhook/vapi";

  const copyWebhook = () => {
    navigator.clipboard.writeText(webhookUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-8 max-w-4xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-slate-400 mt-1">Configure Nova's identity and system connections.</p>
      </div>

      {/* Voice & Identity */}
      <section className="space-y-4">
        <div className="flex items-center space-x-2 text-slate-400">
          <Mic2 size={18} />
          <h2 className="text-sm font-semibold uppercase tracking-wider">Voice & Identity</h2>
        </div>
        <div className="frostrek-card space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Agent Name</label>
              <input 
                type="text" 
                defaultValue="Nova"
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Voice Model</label>
              <select className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm outline-none focus:ring-2 focus:ring-blue-500">
                <option value="nova">OpenAI Nova (Default)</option>
                <option value="shimmer">OpenAI Shimmer</option>
                <option value="alloy">OpenAI Alloy</option>
                <option value="echo">OpenAI Echo</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">First Message</label>
            <textarea 
              defaultValue="Hi! I'm Nova, Frostrek LLP's virtual assistant. How can I help you today?"
              className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm outline-none focus:ring-2 focus:ring-blue-500 h-24"
            />
          </div>
        </div>
      </section>

      {/* Company Info */}
      <section className="space-y-4">
        <div className="flex items-center space-x-2 text-slate-400">
          <Building2 size={18} />
          <h2 className="text-sm font-semibold uppercase tracking-wider">Company Information</h2>
        </div>
        <div className="frostrek-card space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Company Name</label>
              <input 
                type="text" 
                defaultValue="Frostrek LLP"
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Location</label>
              <input 
                type="text" 
                defaultValue="Faridabad, Haryana"
                className="w-full bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          <p className="text-xs text-slate-500 italic">
            Note: Updating these fields will reflect in how Nova answers caller inquiries about the business.
          </p>
        </div>
      </section>

      {/* Connectivity */}
      <section className="space-y-4">
        <div className="flex items-center space-x-2 text-slate-400">
          <Webhook size={18} />
          <h2 className="text-sm font-semibold uppercase tracking-wider">System Integration</h2>
        </div>
        <div className="frostrek-card">
          <label className="block text-xs font-semibold text-slate-500 uppercase mb-2">Vapi Webhook URL</label>
          <div className="flex items-center space-x-2">
            <div className="flex-1 bg-slate-900 border border-slate-700 rounded-lg p-3 text-sm font-mono text-blue-400 overflow-hidden truncate">
              {webhookUrl}
            </div>
            <button 
              onClick={copyWebhook}
              className="p-3 bg-slate-800 hover:bg-slate-700 rounded-lg transition-all text-slate-300"
            >
              {copied ? <Check size={20} className="text-emerald-500" /> : <Copy size={20} />}
            </button>
          </div>
          <p className="text-xs text-slate-500 mt-4 leading-relaxed">
            Copy this URL and set it as the <strong>Server URL</strong> in your Vapi phone number settings or assistant configuration.
          </p>
        </div>
      </section>

      <div className="flex justify-end space-x-4 pt-4">
        <button className="px-6 py-2 rounded-lg border border-slate-700 text-slate-400 hover:bg-slate-800 transition-all font-medium">
          Discard Changes
        </button>
        <button className="px-8 py-2 rounded-lg bg-blue-600 hover:bg-blue-700 text-white transition-all font-semibold flex items-center space-x-2">
          <Save size={18} />
          <span>Save Settings</span>
        </button>
      </div>
    </div>
  );
};

export default SettingsPage;
