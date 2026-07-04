const TOKEN_KEY = 'kimarik_token';
const USER_KEY = 'kimarik_user';

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function getUsername() {
  return localStorage.getItem(USER_KEY);
}

export function saveSession(token, username) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, username);
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

async function request(path, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(path, {
    ...options,
    headers,
  });

  let data = null;
  const text = await response.text();
  if (text) {
    data = JSON.parse(text);
  }

  if (!response.ok) {
    const message = data?.detail || 'Ошибка запроса';
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message));
  }

  return data;
}

export const api = {
  login(username, password) {
    return request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
  },

  logout() {
    return request('/api/auth/logout', { method: 'POST' });
  },

  getStatuses() {
    return request('/api/meta/statuses');
  },

  getApplications(query = '') {
    const suffix = query ? `?q=${encodeURIComponent(query)}` : '';
    return request(`/api/applications${suffix}`);
  },

  createApplication(payload) {
    return request('/api/applications', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateApplication(id, payload) {
    return request(`/api/applications/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
  },

  updateStatus(id, status) {
    return request(`/api/applications/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    });
  },
};
