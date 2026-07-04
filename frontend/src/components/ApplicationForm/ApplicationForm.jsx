import { useState } from 'react';
import './ApplicationForm.css';

const EMPTY_FORM = {
  client_name: '',
  phone: '',
  project: '',
  comment: '',
};

export default function ApplicationForm({ mode, initialData, onClose, onSave }) {
  const [form, setForm] = useState(initialData || EMPTY_FORM);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const title = mode === 'create' ? 'Новая заявка' : `Заявка #${initialData?.id}`;

  function handleChange(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      await onSave({
        client_name: form.client_name.trim(),
        phone: form.phone.trim(),
        project: form.project.trim(),
        comment: form.comment.trim(),
      });
    } catch (err) {
      setError(err.message || 'Не удалось сохранить');
      setLoading(false);
    }
  }

  return (
    <div className="modal" onClick={onClose}>
      <div className="modal__dialog" onClick={(e) => e.stopPropagation()}>
        <div className="modal__header">
          <h2 className="modal__title">{title}</h2>
          <button className="modal__close" type="button" onClick={onClose}>
            ×
          </button>
        </div>

        <form className="app-form" onSubmit={handleSubmit}>
          <label className="app-form__field">
            <span className="app-form__label">ФИО клиента</span>
            <input
              className="app-form__input"
              value={form.client_name}
              onChange={(e) => handleChange('client_name', e.target.value)}
              required
            />
          </label>

          <label className="app-form__field">
            <span className="app-form__label">Телефон</span>
            <input
              className="app-form__input"
              value={form.phone}
              onChange={(e) => handleChange('phone', e.target.value)}
              required
            />
          </label>

          <label className="app-form__field">
            <span className="app-form__label">Проект дома</span>
            <input
              className="app-form__input"
              value={form.project}
              onChange={(e) => handleChange('project', e.target.value)}
              required
            />
          </label>

          <label className="app-form__field">
            <span className="app-form__label">Комментарий</span>
            <textarea
              className="app-form__textarea"
              rows="4"
              value={form.comment}
              onChange={(e) => handleChange('comment', e.target.value)}
            />
          </label>

          {error && <p className="app-form__error">{error}</p>}

          <div className="app-form__actions">
            <button className="app-form__button app-form__button--secondary" type="button" onClick={onClose}>
              Отмена
            </button>
            <button className="app-form__button app-form__button--primary" type="submit" disabled={loading}>
              {loading ? 'Сохранение...' : 'Сохранить'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
