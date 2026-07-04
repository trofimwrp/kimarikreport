import { useState } from 'react';
import './Login.css';

const DEFAULT_CREDS = {
  username: 'manager',
  password: 'manager123',
};

export default function Login({ onLogin }) {
  const [username, setUsername] = useState(DEFAULT_CREDS.username);
  const [password, setPassword] = useState(DEFAULT_CREDS.password);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      await onLogin({ username, password });
    } catch (err) {
      setError(err.message || 'Не удалось войти');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="login">
      <div className="login__card">
        <h1 className="login__title">Система учёта заявок</h1>
        <p className="login__subtitle">Вход для менеджера</p>

        <form className="login__form" onSubmit={handleSubmit}>
          <label className="login__field">
            <span className="login__label">Логин</span>
            <input
              className="login__input"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              required
            />
          </label>

          <label className="login__field">
            <span className="login__label">Пароль</span>
            <input
              className="login__input"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
          </label>

          {error && <p className="login__error">{error}</p>}

          <button className="login__button" type="submit" disabled={loading}>
            {loading ? 'Вход...' : 'Войти'}
          </button>
        </form>
      </div>
    </section>
  );
}
