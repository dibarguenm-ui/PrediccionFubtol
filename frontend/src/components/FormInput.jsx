import React from 'react';
import '../styles/auth.css';

const FormInput = ({ 
  label, 
  type = 'text', 
  name, 
  value, 
  onChange, 
  required = false,
  placeholder = '',
  disabled = false,
  error = null
}) => {
  return (
    <div className="form-group">
      <label htmlFor={name}>{label} {required && <span style={{color: 'red'}}>*</span>}</label>
      <input
        type={type}
        id={name}
        name={name}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        disabled={disabled}
        className={`form-input ${error ? 'input-error' : ''}`}
      />
      {error && <span className="error-text">{error}</span>}
    </div>
  );
};

export default FormInput;
