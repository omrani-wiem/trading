import React from 'react';
import { BrowserRouter, Routes, Route, Link, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from 'react-hot-toast';
import { LayoutDashboard, TrendingUp, LogOut, Shield, Menu, X, Activity, Zap } from 'lucide-react';
import { useAuthStore } from './utils/authStore';
import LoginPage from './pages/LoginPage';
import TradingPage from './pages/TradingPage';
import MonitoringPage from './pages/MonitoringPage';
import PredictionPage from './pages/PredictionPage';

const queryClient = new QueryClient();

const Layout = ({ children }) => {
  const { user, logout } = useAuthStore();
  const [isSidebarOpen, setIsSidebarOpen] = React.useState(true);

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Sidebar */}
      <aside
        className={`fixed top-0 left-0 h-full bg-slate-800 border-r border-slate-700 transition-all duration-300 z-20 ${
          isSidebarOpen ? 'w-64' : 'w-20'
        }`}
      >
        <div className="p-4">
          <div className="flex items-center justify-between mb-8">
            {isSidebarOpen && (
              <h1 className="text-xl font-bold text-white">Trading Pro</h1>
            )}
            <button
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              className="p-2 hover:bg-slate-700 rounded-lg transition-colors"
            >
              {isSidebarOpen ? (
                <X className="w-5 h-5 text-white" />
              ) : (
                <Menu className="w-5 h-5 text-white" />
              )}
            </button>
          </div>

          <nav className="space-y-2">
            <Link
              to="/dashboard"
              className="flex items-center space-x-3 px-4 py-3 text-white hover:bg-slate-700 rounded-lg transition-colors"
            >
              <LayoutDashboard className="w-5 h-5" />
              {isSidebarOpen && <span>Dashboard</span>}
            </Link>
            
            <Link
              to="/trading"
              className="flex items-center space-x-3 px-4 py-3 text-white bg-primary-600 rounded-lg"
            >
              <TrendingUp className="w-5 h-5" />
              {isSidebarOpen && <span>Trading</span>}
            </Link>

            <Link
              to="/monitoring"
              className="flex items-center space-x-3 px-4 py-3 text-white hover:bg-slate-700 rounded-lg transition-colors"
            >
              <Activity className="w-5 h-5" />
              {isSidebarOpen && <span>Monitoring IA</span>}
            </Link>

            <Link
              to="/predictions"
              className="flex items-center space-x-3 px-4 py-3 text-white hover:bg-slate-700 rounded-lg transition-colors"
            >
              <Zap className="w-5 h-5" />
              {isSidebarOpen && <span>Prédictions</span>}
            </Link>
          </nav>
        </div>

        {/* User info & logout */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-slate-700">
          {user && isSidebarOpen && (
            <div className="mb-3">
              <p className="text-white font-semibold text-sm">{user.username}</p>
              <p className="text-slate-400 text-xs">{user.email}</p>
              <div className="flex items-center space-x-1 mt-2">
                <Shield className="w-3 h-3 text-green-400" />
                <span className="text-green-400 text-xs">Compte vérifié</span>
              </div>
            </div>
          )}
          <button
            onClick={logout}
            className="flex items-center space-x-3 px-4 py-3 text-red-400 hover:bg-slate-700 rounded-lg transition-colors w-full"
          >
            <LogOut className="w-5 h-5" />
            {isSidebarOpen && <span>Déconnexion</span>}
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main
        className={`transition-all duration-300 ${
          isSidebarOpen ? 'ml-64' : 'ml-20'
        }`}
      >
        <div className="p-6">{children}</div>
      </main>
    </div>
  );
};

const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return <Layout>{children}</Layout>;
};

function App() {
  const { fetchUser, isAuthenticated } = useAuthStore();

  React.useEffect(() => {
    if (isAuthenticated) {
      fetchUser();
    }
  }, [isAuthenticated, fetchUser]);

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <TradingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/trading"
            element={
              <ProtectedRoute>
                <TradingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/monitoring"
            element={
              <ProtectedRoute>
                <MonitoringPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/predictions"
            element={
              <ProtectedRoute>
                <PredictionPage />
              </ProtectedRoute>
            }
          />
          <Route path="/" element={<Navigate to="/trading" replace />} />
        </Routes>
      </BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          className: 'bg-slate-800 text-white',
          style: {
            background: '#1e293b',
            color: '#fff',
            border: '1px solid #334155',
          },
        }}
      />
    </QueryClientProvider>
  );
}

export default App;
