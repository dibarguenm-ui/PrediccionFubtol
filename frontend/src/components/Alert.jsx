import React from 'react';
import '../styles/auth.css';

const Alert = ({ type = 'info', message, onClose }) => {
  if (!message) return null;

  return (
    <div className={`alert alert-${type}`}>
      <span>{message}</span>
      {onClose && (
        <button 
          onClick={onClose}
          style={{
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            float: 'right',
            fontSize: '18px',
            fontWeight: 'bold'
          }}
        >
          ×
        </button>
      )}
    </div>
  );
};

export default Alert;
