import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, 
  PhoneOutgoing, 
  History, 
  UserRound, 
  Settings, 
  Menu,
  X,
  Phone
} from 'lucide-react';

// Pages
import Dashboard from './pages/Dashboard';
import OutboundCalls from './pages/OutboundCalls';
import CallLogs from './pages/CallLogs';
import CallbackQueue from './pages/CallbackQueue';
import SettingsPage from './pages/Settings';

const SidebarItem = ({ to, icon: Icon, label, active }) => (
  <Link 
    to={to} 
    className={`frostrek-sidebar-item ${active ? 'active' : ''}`}
  >
    <Icon size={20} />
    <span>{label}</span>
  </Link>
);

const AppContent = () => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const location = useLocation();

  return (
    <div className="flex min-h-screen bg-frostrek-dark text-slate-100">
      {/* Sidebar */}
      <aside 
        className={`${
          isSidebarOpen ? 'w-64' : 'w-20'
        } bg-slate-900 border-r border-slate-800 transition-all duration-300 flex flex-col`}
      >
        <div className="p-6 flex items-center space-x-3">
          <div className="bg-blue-600 p-2 rounded-lg">
            <Phone size={24} className="text-white" />
          </div>
          {isSidebarOpen && <span className="text-xl font-bold tracking-tight">NOVA AI</span>}
        </div>

        <nav className="flex-1 px-4 space-y-2 mt-4">
          <SidebarItem 
            to="/" 
            icon={LayoutDashboard} 
            label={isSidebarOpen ? "Dashboard" : ""} 
            active={location.pathname === "/"} 
          />
          <SidebarItem 
            to="/outbound" 
            icon={PhoneOutgoing} 
            label={isSidebarOpen ? "Outbound Calls" : ""} 
            active={location.pathname === "/outbound"} 
          />
          <SidebarItem 
            to="/logs" 
            icon={History} 
            label={isSidebarOpen ? "Call Logs" : ""} 
            active={location.pathname === "/logs"} 
          />
          <SidebarItem 
            to="/callbacks" 
            icon={UserRound} 
            label={isSidebarOpen ? "Callback Queue" : ""} 
            active={location.pathname === "/callbacks"} 
          />
          <SidebarItem 
            to="/settings" 
            icon={Settings} 
            label={isSidebarOpen ? "Settings" : ""} 
            active={location.pathname === "/settings"} 
          />
        </nav>

        <div className="p-4 border-t border-slate-800">
          <button 
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
            className="w-full flex items-center justify-center p-2 rounded-lg hover:bg-slate-800"
          >
            {isSidebarOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto p-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/outbound" element={<OutboundCalls />} />
          <Route path="/logs" element={<CallLogs />} />
          <Route path="/callbacks" element={<CallbackQueue />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  );
};

const App = () => {
  return (
    <Router>
      <AppContent />
    </Router>
  );
};

export default App;
