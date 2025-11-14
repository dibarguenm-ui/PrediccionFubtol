import { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import Alert from '../components/Alert';
import authService from '../services/authService';
import '../styles/auth.css';

function ResetPassword() {
  const { uid, token } = useParams();
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    new_password: '',
    confirm_password: ''
  });
  const [alert, setAlert] = useState({ show: false, type: '', message: '' });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setAlert({ show: false, type: '', message: '' });

    if (formData.new_password !== formData.confirm_password) {
      setAlert({
        show: true,
        type: 'error',
        message: 'Las contraseñas no coinciden'
      });
      return;
    }

    if (formData.new_password.length < 6) {
      setAlert({
        show: true,
        type: 'error',
        message: 'La contraseña debe tener al menos 6 caracteres'
      });
      return;
    }

    setLoading(true);

    try {
      const response = await authService.resetPassword(uid, token, formData.new_password);
      setAlert({
        show: true,
        type: 'success',
        message: response.message || 'Contraseña actualizada exitosamente'
      });
      
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (error) {
      setAlert({
        show: true,
        type: 'error',
        message: error.response?.data?.error || 'Error al restablecer la contraseña'
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>Nueva Contraseña</h1>
          <p>Ingresa tu nueva contraseña</p>
        </div>

        {alert.show && (
          <Alert type={alert.type} message={alert.message} />
        )}

        <form className="auth-form" onSubmit={handleSubmit}>
          <FormInput
            label="Nueva Contraseña"
            type="password"
            name="new_password"
            value={formData.new_password}
            onChange={handleChange}
            placeholder="Mínimo 6 caracteres"
            required
          />

          <FormInput
            label="Confirmar Contraseña"
            type="password"
            name="confirm_password"
            value={formData.confirm_password}
            onChange={handleChange}
            placeholder="Repite tu contraseña"
            required
          />

          <Button type="submit" fullWidth loading={loading}>
            Restablecer Contraseña
          </Button>
        </form>

        <div className="auth-footer">
          <Link to="/login" className="auth-link">
            Volver al inicio de sesión
          </Link>
        </div>
      </div>
    </div>
  );
}

export default ResetPassword;
