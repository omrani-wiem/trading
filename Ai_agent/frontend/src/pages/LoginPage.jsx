import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../utils/authStore';
import { Lock, Mail, User, Shield } from 'lucide-react';
import toast from 'react-hot-toast';

const LoginPage = () => {
  const navigate = useNavigate();
  const { login, error: authError } = useAuthStore();
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    email: '',
    full_name: ''
  });
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      if (isLogin) {
        console.log('Tentative de connexion avec:', formData.username);
        const result = await login({ username: formData.username, password: formData.password });
        console.log('Connexion réussie, résultat:', result);
        toast.success('Connexion réussie!');
        navigate('/dashboard');
      } else {
        console.log('Tentative d\'inscription avec:', formData);
        const { register } = useAuthStore.getState();
        const result = await register(formData);
        console.log('Inscription réussie, résultat:', result);
        toast.success('Inscription réussie!');
        navigate('/dashboard');
      }
    } catch (error) {
      console.error('Erreur d\'authentification:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Erreur lors de l\'authentification';
      toast.error(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Logo et titre */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-600 rounded-full mb-4">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-white mb-2">Plateforme de Trading</h1>
          <p className="text-slate-400">Régulée AMF & FCA | Sécurisée & Professionnelle</p>
        </div>

        {/* Formulaire */}
        <div className="bg-slate-800 rounded-lg p-8 border border-slate-700 shadow-xl">
          <div className="flex mb-6 bg-slate-700 rounded-lg p-1">
            <button
              onClick={() => setIsLogin(true)}
              className={`flex-1 py-2 rounded-md font-semibold transition-colors ${
                isLogin
                  ? 'bg-primary-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Connexion
            </button>
            <button
              onClick={() => setIsLogin(false)}
              className={`flex-1 py-2 rounded-md font-semibold transition-colors ${
                !isLogin
                  ? 'bg-primary-600 text-white'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              Inscription
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {!isLogin && (
              <>
                <div>
                  <label className="block text-slate-300 text-sm font-medium mb-2">
                    <div className="flex items-center space-x-2">
                      <Mail className="w-4 h-4" />
                      <span>Email</span>
                    </div>
                  </label>
                  <input
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                    required={!isLogin}
                  />
                </div>

                <div>
                  <label className="block text-slate-300 text-sm font-medium mb-2">
                    <div className="flex items-center space-x-2">
                      <User className="w-4 h-4" />
                      <span>Nom complet</span>
                    </div>
                  </label>
                  <input
                    type="text"
                    value={formData.full_name}
                    onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                    className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                  />
                </div>
              </>
            )}

            <div>
              <label className="block text-slate-300 text-sm font-medium mb-2">
                <div className="flex items-center space-x-2">
                  <User className="w-4 h-4" />
                  <span>Nom d'utilisateur ou email</span>
                </div>
              </label>
              <input
                type="text"
                value={formData.username}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                required
              />
            </div>

            <div>
              <label className="block text-slate-300 text-sm font-medium mb-2">
                <div className="flex items-center space-x-2">
                  <Lock className="w-4 h-4" />
                  <span>Mot de passe</span>
                </div>
              </label>
              <input
                type="password"
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                required
              />
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-primary-600 hover:bg-primary-700 text-white font-semibold py-3 rounded-lg transition-colors disabled:opacity-50"
            >
              {isLoading ? (
                <span className="flex items-center justify-center">
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                  Traitement...
                </span>
              ) : (
                isLogin ? 'Se connecter' : 'S\'inscrire'
              )}
            </button>

            {authError && (
              <div className="bg-red-900/30 border border-red-700 rounded-lg px-3 py-2 text-sm text-red-200">
                {authError}
              </div>
            )}
          </form>

          {isLogin && (
            <div className="mt-4 p-3 rounded-lg border border-sky-700 bg-sky-900/20">
              <p className="text-xs text-sky-300 font-semibold">Compte de demonstration</p>
              <p className="text-xs text-sky-200 mt-1">Identifiant: <span className="font-semibold">demo</span> ou <span className="font-semibold">demo@trading.com</span></p>
              <p className="text-xs text-sky-200">Mot de passe: <span className="font-semibold">demo123</span></p>
            </div>
          )}

          {/* Sécurité */}
          <div className="mt-6 p-4 bg-green-900/20 border border-green-600 rounded-lg">
            <div className="flex items-center space-x-2 text-green-400 text-sm">
              <Shield className="w-4 h-4" />
              <span className="font-semibold">Sécurité renforcée</span>
            </div>
            <p className="text-green-200 text-xs mt-1">
              Authentification 2FA disponible | KYC vérifié | Conformité AMF/FCA
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
