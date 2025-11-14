import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import Alert from '../components/Alert';
import '../styles/auth.css';

export default function Register() {
  const navigate = useNavigate();
  const { register } = useAuth();
  
  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
    password2: '',
    first_name: '',
    last_name: '',
    team_preference: '',
    phone: ''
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
      await register(form);
      setMessage({ type: 'success', text: '¡Registro exitoso! Redirigiendo...' });
      setTimeout(() => navigate('/dashboard'), 1500);
    } catch (err) {
      const errorMsg = err.username?.[0] || err.email?.[0] || err.password?.[0] || 
                       err.message || 'Error al registrar usuario';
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
          <p>Crea tu cuenta para comenzar</p>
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
            label="Nombre de usuario"
            name="username"
            value={form.username}
            onChange={handleChange}
            placeholder="usuario123"
            required
          />

          <FormInput
            label="Correo electrónico"
            type="email"
            name="email"
            value={form.email}
            onChange={handleChange}
            placeholder="correo@ejemplo.com"
            required
          />

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <FormInput
              label="Nombre"
              name="first_name"
              value={form.first_name}
              onChange={handleChange}
              placeholder="Juan"
            />

            <FormInput
              label="Apellido"
              name="last_name"
              value={form.last_name}
              onChange={handleChange}
              placeholder="Pérez"
            />
          </div>

          <FormInput
            label="Equipo favorito"
            name="team_preference"
            value={form.team_preference}
            onChange={handleChange}
            placeholder="Atlético Nacional, Millonarios, etc."
          />

          <FormInput
            label="Teléfono"
            type="tel"
            name="phone"
            value={form.phone}
            onChange={handleChange}
            placeholder="+57 300 123 4567"
          />

          <FormInput
            label="Contraseña"
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            placeholder="Mínimo 8 caracteres"
            required
          />

          <FormInput
            label="Confirmar contraseña"
            type="password"
            name="password2"
            value={form.password2}
            onChange={handleChange}
            placeholder="Confirma tu contraseña"
            required
          />

          <Button type="submit" loading={loading} fullWidth>
            Registrarme
          </Button>
        </form>

        <div className="auth-footer">
          ¿Ya tienes una cuenta? <Link to="/login">Inicia sesión</Link>
        </div>
      </div>
    </div>
  );
}
