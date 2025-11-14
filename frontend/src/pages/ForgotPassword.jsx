import { useState } from 'react';
import { Link } from 'react-router-dom';
import FormInput from '../components/FormInput';
import Button from '../components/Button';
import Alert from '../components/Alert';
import authService from '../services/authService';
import '../styles/auth.css';

function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [alert, setAlert] = useState({ show: false, type: '', message: '' });
  const [loading, setLoading] = useState(false);
  const [devLink, setDevLink] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setAlert({ show: false, type: '', message: '' });
    setDevLink(null);

    try {
      const response = await authService.requestPasswordReset(email);
      
      // Si estamos en modo desarrollo y hay un enlace
      if (response.dev_mode && response.reset_url) {
        setDevLink(response.reset_url);
        setAlert({
          show: true,
          type: 'success',
          message: 'Enlace generado en modo desarrollo. Haz clic en el botón de abajo o revisa la consola del servidor.'
        });
      } else {
        setAlert({
          show: true,
          type: 'success',
          message: response.message || 'Se ha enviado un enlace de recuperación a tu correo electrónico'
        });
      }
      setEmail('');
    } catch (error) {
      setAlert({
        show: true,
        type: 'error',
        message: error.error || error.message || 'Error al enviar el correo de recuperación'
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>Recuperar Contraseña</h1>
          <p>Ingresa tu correo electrónico para recibir un enlace de recuperación</p>
        </div>

        {alert.show && (
          <Alert type={alert.type} message={alert.message} />
        )}

        <form className="auth-form" onSubmit={handleSubmit}>
          <FormInput
            label="Correo Electrónico"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="tu@email.com"
            required
          />

          <Button type="submit" fullWidth loading={loading}>
            Enviar Enlace de Recuperación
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

export default ForgotPassword;
