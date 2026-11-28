/** RF-10.1: Pantalla de Inicio de Sesión con Cuentas de Prueba (Responsable: Emiliano) */
import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const [email, setEmail] = useState('admin@monitoreo.mx');
  const [password, setPassword] = useState('Admin123!');
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setError('');
      await login(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de inicio de sesión');
    }
  };

  return (
    <div style={{ maxWidth: 420, margin: '80px auto', padding: 28, background: '#0f172a', borderRadius: 12, border: '1px solid #1e293b' }}>
      <h2 style={{ marginTop: 0 }}>Monitoreo Atmosférico 2D/3D</h2>
      <p style={{ color: '#94a3b8', fontSize: 14 }}>Proyecto Cálculo de Varias Variables</p>
      <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 12 }}>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Correo electrónico"
          style={{ padding: 10, borderRadius: 6, border: '1px solid #334155', background: '#1e293b', color: '#fff' }}
        />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Contraseña"
          style={{ padding: 10, borderRadius: 6, border: '1px solid #334155', background: '#1e293b', color: '#fff' }}
        />
        {error && <div style={{ color: '#f87171', fontSize: 13 }}>{error}</div>}
        <button type="submit" style={{ padding: 10, borderRadius: 6, background: '#2563eb', color: '#fff', border: 'none', fontWeight: 600, cursor: 'pointer' }}>
          Iniciar Sesión
        </button>
      </form>
    </div>
  );
};
