import { useEffect, useState } from 'react';
import { api, clearSession, getToken, getUsername, saveSession } from './api/client';
import Login from './components/Login/Login';
import Dashboard from './components/Dashboard/Dashboard';
import './App.css';

export default function App() {
  const [isAuth, setIsAuth] = useState(Boolean(getToken()));
  const [username, setUsername] = useState(getUsername() || '');

  useEffect(() => {
    if (getToken()) {
      setIsAuth(true);
      setUsername(getUsername() || '');
    }
  }, []);

  async function handleLogin(credentials) {
    const data = await api.login(credentials.username, credentials.password);
    saveSession(data.token, data.username);
    setUsername(data.username);
    setIsAuth(true);
  }

  async function handleLogout() {
    try {
      if (getToken()) {
        await api.logout();
      }
    } catch {
      // ignore logout errors
    } finally {
      clearSession();
      setIsAuth(false);
      setUsername('');
    }
  }

  return (
    <div className="app">
      {!isAuth ? (
        <Login onLogin={handleLogin} />
      ) : (
        <Dashboard username={username} onLogout={handleLogout} />
      )}
    </div>
  );
}
