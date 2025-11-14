import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import adminService from '../services/adminService';
import Alert from '../components/Alert';
import '../styles/admin.css';

export default function AdminDashboard() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [searchTerm, setSearchTerm] = useState('');
  const [filters, setFilters] = useState({
    is_premium: undefined,
    is_active: undefined,
    is_staff: undefined,
  });

  useEffect(() => {
    // Verificar si el usuario es administrador
    if (!user?.is_staff) {
      navigate('/dashboard');
      return;
    }
    
    loadData();
  }, [user, navigate]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [statsData, usersData] = await Promise.all([
        adminService.getStats(),
        adminService.getUsers({ search: searchTerm, ...filters })
      ]);
      setStats(statsData);
      setUsers(usersData);
    } catch (error) {
      setMessage({ type: 'error', text: error.message || 'Error al cargar datos' });
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    setLoading(true);
    try {
      const usersData = await adminService.getUsers({ search: searchTerm, ...filters });
      setUsers(usersData);
    } catch (error) {
      setMessage({ type: 'error', text: error.message || 'Error al buscar usuarios' });
    } finally {
      setLoading(false);
    }
  };

  const handleToggleStatus = async (userId) => {
    try {
      const response = await adminService.toggleUserStatus(userId);
      setMessage({ type: 'success', text: response.message });
      loadData();
    } catch (error) {
      setMessage({ type: 'error', text: error.message || 'Error al cambiar estado' });
    }
  };

  const handleTogglePremium = async (userId) => {
    try {
      const response = await adminService.togglePremium(userId);
      setMessage({ type: 'success', text: response.message });
      loadData();
    } catch (error) {
      setMessage({ type: 'error', text: error.message || 'Error al cambiar premium' });
    }
  };

  const handleDeleteUser = async (userId, username) => {
    if (!window.confirm(`¿Estás seguro de eliminar al usuario "${username}"?`)) {
      return;
    }
    
    try {
      const response = await adminService.deleteUser(userId);
      setMessage({ type: 'success', text: response.message });
      loadData();
    } catch (error) {
      setMessage({ type: 'error', text: error.message || 'Error al eliminar usuario' });
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const getInitials = (name) => {
    if (!name) return '?';
    return name.charAt(0).toUpperCase();
  };

  if (loading && !stats) {
    return (
      <div className="admin-loading">
        <div className="spinner"></div>
        <p>Cargando panel de administración...</p>
      </div>
    );
  }

  return (
    <div className="admin-dashboard">
      {/* Navbar */}
      <nav className="navbar">
        <div className="container navbar-content">
          <a href="/admin" className="navbar-brand">
            <span style={{ fontSize: '1.5rem', marginRight: '0.5rem' }}>⚙️</span>
            Panel de Administración
          </a>
          <div className="navbar-user">
            <div className="user-info">
              <div className="user-avatar admin">
                {getInitials(user?.username || '')}
              </div>
              <div>
                <div style={{ fontWeight: 600 }}>{user?.username}</div>
                <div style={{ fontSize: '12px', opacity: 0.9 }}>
                  Administrador
                </div>
              </div>
            </div>
            <button onClick={() => navigate('/dashboard')} className="btn btn-secondary">
              Dashboard Normal
            </button>
            <button onClick={handleLogout} className="btn btn-secondary">
              Cerrar Sesión
            </button>
          </div>
        </div>
      </nav>

      <div className="admin-content">
        <div className="container">
          {/* Título */}
          <div className="admin-header">
            <h1>Panel de Administración</h1>
            <p>Gestiona usuarios y visualiza estadísticas del sistema</p>
          </div>

          {/* Mensajes */}
          {message.text && (
            <Alert 
              type={message.type} 
              message={message.text} 
              onClose={() => setMessage({ type: '', text: '' })}
            />
          )}

          {/* Estadísticas */}
          {stats && (
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-icon primary">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                    <circle cx="9" cy="7" r="4"></circle>
                    <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                    <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.total_users}</div>
                  <div className="stat-label">Total Usuarios</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon success">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                    <polyline points="22 4 12 14.01 9 11.01"></polyline>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.active_users}</div>
                  <div className="stat-label">Usuarios Activos</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon warning">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.premium_users}</div>
                  <div className="stat-label">Usuarios Premium</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon info">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.staff_users}</div>
                  <div className="stat-label">Administradores</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon secondary">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="16" y1="2" x2="16" y2="6"></line>
                    <line x1="8" y1="2" x2="8" y2="6"></line>
                    <line x1="3" y1="10" x2="21" y2="10"></line>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.new_users_today}</div>
                  <div className="stat-label">Nuevos Hoy</div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-icon secondary">
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="12" y1="1" x2="12" y2="23"></line>
                    <path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>
                  </svg>
                </div>
                <div className="stat-info">
                  <div className="stat-value">{stats.new_users_week}</div>
                  <div className="stat-label">Nuevos (7 días)</div>
                </div>
              </div>
            </div>
          )}

          {/* Búsqueda y Filtros */}
          <div className="admin-tools">
            <div className="search-bar">
              <input
                type="text"
                placeholder="Buscar por nombre, email o username..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
              <button onClick={handleSearch} className="btn btn-primary">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ marginRight: '0.5rem' }}>
                  <circle cx="11" cy="11" r="8"></circle>
                  <path d="m21 21-4.35-4.35"></path>
                </svg>
                Buscar
              </button>
            </div>

            <div className="filter-bar">
              <select 
                value={filters.is_active === undefined ? '' : filters.is_active}
                onChange={(e) => setFilters({ ...filters, is_active: e.target.value === '' ? undefined : e.target.value === 'true' })}
              >
                <option value="">Todos los estados</option>
                <option value="true">Solo activos</option>
                <option value="false">Solo inactivos</option>
              </select>

              <select 
                value={filters.is_premium === undefined ? '' : filters.is_premium}
                onChange={(e) => setFilters({ ...filters, is_premium: e.target.value === '' ? undefined : e.target.value === 'true' })}
              >
                <option value="">Todos los planes</option>
                <option value="true">Solo premium</option>
                <option value="false">Solo gratis</option>
              </select>

              <button onClick={loadData} className="btn btn-filter">
                Aplicar Filtros
              </button>
            </div>
          </div>

          {/* Tabla de Usuarios */}
          <div className="users-table-container">
            <h2>Usuarios Registrados ({users.length})</h2>
            
            {loading ? (
              <div className="table-loading">Cargando usuarios...</div>
            ) : users.length === 0 ? (
              <div className="table-empty">No se encontraron usuarios</div>
            ) : (
              <table className="users-table">
                <thead>
                  <tr>
                    <th>Usuario</th>
                    <th>Email</th>
                    <th>Nombre Completo</th>
                    <th>Equipo</th>
                    <th>Estado</th>
                    <th>Plan</th>
                    <th>Registro</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td>
                        <div className="user-cell">
                          <div className="user-avatar-small">
                            {getInitials(u.username)}
                          </div>
                          <div>
                            <div className="user-username">{u.username}</div>
                            {u.is_staff && <span className="badge-small badge-admin">Admin</span>}
                          </div>
                        </div>
                      </td>
                      <td>{u.email}</td>
                      <td>{u.full_name || '-'}</td>
                      <td>{u.team_preference || '-'}</td>
                      <td>
                        <span className={`badge ${u.is_active ? 'badge-success' : 'badge-danger'}`}>
                          {u.is_active ? 'Activo' : 'Inactivo'}
                        </span>
                      </td>
                      <td>
                        <span className={`badge ${u.is_premium ? 'badge-premium' : 'badge-free'}`}>
                          {u.is_premium ? '⭐ Premium' : 'Gratis'}
                        </span>
                      </td>
                      <td>{new Date(u.date_joined).toLocaleDateString('es-CO')}</td>
                      <td>
                        <div className="action-buttons">
                          <button
                            onClick={() => handleToggleStatus(u.id)}
                            className="btn-icon"
                            title={u.is_active ? 'Desactivar' : 'Activar'}
                            disabled={u.id === user.id}
                          >
                            {u.is_active ? '🔒' : '✓'}
                          </button>
                          <button
                            onClick={() => handleTogglePremium(u.id)}
                            className="btn-icon"
                            title={u.is_premium ? 'Quitar Premium' : 'Hacer Premium'}
                          >
                            {u.is_premium ? '★' : '◇'}
                          </button>
                          <button
                            onClick={() => handleDeleteUser(u.id, u.username)}
                            className="btn-icon btn-danger"
                            title="Eliminar"
                            disabled={u.id === user.id}
                          >
                            ×
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
