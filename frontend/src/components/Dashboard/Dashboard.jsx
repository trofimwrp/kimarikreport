import { useCallback, useEffect, useState } from 'react';
import { api } from '../../api/client';
import ApplicationForm from '../ApplicationForm/ApplicationForm';
import ApplicationTable from '../ApplicationTable/ApplicationTable';
import './Dashboard.css';

export default function Dashboard({ username, onLogout }) {
  const [applications, setApplications] = useState([]);
  const [statuses, setStatuses] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [formMode, setFormMode] = useState(null);
  const [selected, setSelected] = useState(null);

  const loadApplications = useCallback(async (query = '') => {
    setLoading(true);
    setError('');

    try {
      const appsData = await api.getApplications(query);
      setApplications(appsData.items);
    } catch (err) {
      setError(err.message || 'Не удалось загрузить данные');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    async function init() {
      try {
        const statusesData = await api.getStatuses();
        setStatuses(statusesData.statuses);
        await loadApplications('');
      } catch (err) {
        setError(err.message || 'Не удалось загрузить данные');
        setLoading(false);
      }
    }

    init();
  }, [loadApplications]);

  function handleSearchSubmit(event) {
    event.preventDefault();
    loadApplications(search);
  }

  function openCreateForm() {
    setSelected(null);
    setFormMode('create');
  }

  function openEditForm(app) {
    setSelected(app);
    setFormMode('edit');
  }

  function closeForm() {
    setFormMode(null);
    setSelected(null);
  }

  async function handleSave(payload) {
    if (formMode === 'create') {
      await api.createApplication(payload);
    } else if (selected) {
      await api.updateApplication(selected.id, payload);
    }

    closeForm();
    await loadApplications(search);
  }

  async function handleStatusChange(appId, status) {
    await api.updateStatus(appId, status);
    await loadApplications(search);
  }

  return (
    <div className="dashboard">
      <header className="dashboard__header">
        <div>
          <h1 className="dashboard__title">Заявки</h1>
          <p className="dashboard__user">Менеджер: {username}</p>
        </div>
        <button className="dashboard__logout" type="button" onClick={onLogout}>
          Выйти
        </button>
      </header>

      <section className="dashboard__toolbar">
        <form className="dashboard__search" onSubmit={handleSearchSubmit}>
          <input
            className="dashboard__search-input"
            placeholder="Поиск по ФИО, телефону, проекту..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button className="dashboard__search-button" type="submit">
            Найти
          </button>
        </form>

        <button className="dashboard__add-button" type="button" onClick={openCreateForm}>
          + Добавить заявку
        </button>
      </section>

      {error && <p className="dashboard__error">{error}</p>}

      <ApplicationTable
        items={applications}
        statuses={statuses}
        loading={loading}
        onEdit={openEditForm}
        onStatusChange={handleStatusChange}
      />

      {formMode && (
        <ApplicationForm
          mode={formMode}
          initialData={selected}
          onClose={closeForm}
          onSave={handleSave}
        />
      )}
    </div>
  );
}
