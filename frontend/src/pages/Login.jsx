import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import Alert from '../components/Alert';
import '../styles/auth.css';

export default function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();
  
  const [form, setForm] = useState({
    username: '',
    password: ''
  });
  
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ type: '', text: '' });

    try {
      await login(form);
      setMessage({ type: 'success', text: '¡Login exitoso! Redirigiendo...' });
      setTimeout(() => navigate('/dashboard'), 1000);
    } catch (err) {
      const errorMsg = err.non_field_errors?.[0] || err.message || 'Credenciales inválidas';
      setMessage({ type: 'error', text: errorMsg });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>⚽ Predicción Liga BetPlay</h1>
          <p>Inicia sesión para continuar</p>
        </div>

        {message.text && (
          <Alert 
            type={message.type} 
            message={message.text} 
            onClose={() => setMessage({ type: '', text: '' })}
          />
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          <FormInput
            label="Usuario o Email"
            name="username"
            value={form.username}
            onChange={handleChange}
            placeholder="usuario o correo@ejemplo.com"
            required
          />

          <FormInput
            label="Contraseña"
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            placeholder="Tu contraseña"
            required
          />

          <Button type="submit" loading={loading} fullWidth>
            Iniciar Sesión
          </Button>
        </form>

        <div className="auth-footer">
          <Link to="/forgot-password" className="auth-link" style={{ display: 'block', marginBottom: '10px' }}>
            ¿Olvidaste tu contraseña?
          </Link>
          ¿No tienes una cuenta? <Link to="/register">Regístrate aquí</Link>
        </div>
      </div>
    </div>
  );
}
