import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import '../styles/dashboard.css';

export default function Dashboard() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const getInitials = (name) => {
    if (!name) return '?';
    return name.charAt(0).toUpperCase();
  };

  return (
    <div className="dashboard">
      {/* Navbar */}
      <nav className="navbar">
        <div className="container navbar-content">
          <a href="/dashboard" className="navbar-brand">
            <span style={{ fontSize: '1.5rem', marginRight: '0.5rem' }}>⚽</span>
            Predicción BetPlay
          </a>
          <div className="navbar-user">
            <div className="user-info">
              <div className="user-avatar">
                {getInitials(user?.username || '')}
              </div>
              <div>
                <div style={{ fontWeight: 600 }}>{user?.username}</div>
                <div style={{ fontSize: '12px', opacity: 0.9 }}>
                  {user?.email}
                </div>
              </div>
            </div>
            {user?.is_staff && (
              <button onClick={() => navigate('/admin')} className="btn btn-primary">
                <span style={{ marginRight: '0.3rem' }}>⚙️</span>
                Panel Admin
              </button>
            )}
            <button onClick={handleLogout} className="btn btn-secondary">
              Cerrar Sesión
            </button>
          </div>
        </div>
      </nav>

      {/* Contenido Principal */}
      <div className="dashboard-content">
        <div className="container">
          <header className="dashboard-header">
            <div className="header-content">
              <h1 className="dashboard-title">
                ⚽ Predicción Liga BetPlay
              </h1>
            </div>
          </header>

          {/* Grid de estadísticas */}
          <div className="dashboard-grid">
            <div className="card">
              <div className="card-header">
                <div>
                  <div className="card-title">Predicciones</div>
                </div>
                <div className="card-icon primary">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="18" y1="20" x2="18" y2="10"></line>
                    <line x1="12" y1="20" x2="12" y2="4"></line>
                    <line x1="6" y1="20" x2="6" y2="14"></line>
                  </svg>
                </div>
              </div>
              <div className="card-body">
                <div className="card-stat">{user?.total_predictions || 0}</div>
                <p>Predicciones realizadas</p>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <div className="card-title">Equipo Favorito</div>
                </div>
                <div className="card-icon success">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="12" cy="12" r="10"></circle>
                    <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                    <path d="M2 12h20"></path>
                  </svg>
                </div>
              </div>
              <div className="card-body">
                <div className="card-stat" style={{ fontSize: '20px' }}>
                  {user?.team_preference || 'No seleccionado'}
                </div>
                <p>Tu equipo preferido</p>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <div className="card-title">Estado de Cuenta</div>
                </div>
                <div className="card-icon warning">
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                    <circle cx="12" cy="7" r="4"></circle>
                  </svg>
                </div>
              </div>
              <div className="card-body">
                <span className={`badge ${user?.is_premium ? 'badge-premium' : 'badge-free'}`}>
                  {user?.is_premium ? '★ Premium' : 'Gratis'}
                </span>
                <p style={{ marginTop: '12px' }}>
                  {user?.is_premium ? 'Acceso completo' : 'Mejora a Premium'}
                </p>
              </div>
            </div>
          </div>

          {/* Perfil del usuario */}
          <div className="profile-card">
            <div className="profile-header">
              <div className="profile-avatar">
                {getInitials(user?.username || '')}
              </div>
              <div className="profile-info">
                <h2>{user?.first_name && user?.last_name 
                    ? `${user.first_name} ${user.last_name}` 
                    : user?.username}
                </h2>
                <p>Miembro desde {new Date(user?.date_joined).toLocaleDateString('es-CO')}</p>
              </div>
            </div>

            <div className="profile-details">
              <div className="profile-field">
                <span className="profile-field-label">Nombre de usuario</span>
                <span className="profile-field-value">{user?.username}</span>
              </div>
              <div className="profile-field">
                <span className="profile-field-label">Correo electrónico</span>
                <span className="profile-field-value">{user?.email}</span>
              </div>
              {user?.phone && (
                <div className="profile-field">
                  <span className="profile-field-label">Teléfono</span>
                  <span className="profile-field-value">{user.phone}</span>
                </div>
              )}
              <div className="profile-field">
                <span className="profile-field-label">Equipo favorito</span>
                <span className="profile-field-value">
                  {user?.team_preference || 'No seleccionado'}
                </span>
              </div>
            </div>

            <div style={{ marginTop: '24px', textAlign: 'center' }}>
              <p style={{ 
                color: '#6b7280', 
                fontSize: '14px', 
                fontStyle: 'italic',
                padding: '20px',
                backgroundColor: '#f3f4f6',
                borderRadius: '8px'
              }}>
                🚀 Próximamente: Sistema de predicciones con IA para la Liga BetPlay
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
