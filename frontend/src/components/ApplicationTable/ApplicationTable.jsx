import { statusClass } from '../../utils/status';
import './ApplicationTable.css';

export default function ApplicationTable({ items, statuses, loading, onEdit, onStatusChange }) {
  if (loading) {
    return <p className="applications__empty">Загрузка...</p>;
  }

  if (!items.length) {
    return <p className="applications__empty">Заявки не найдены</p>;
  }

  return (
    <div className="applications">
      <table className="applications__table">
        <thead className="applications__head">
          <tr className="applications__row applications__row--head">
            <th className="applications__cell">ID</th>
            <th className="applications__cell">ФИО</th>
            <th className="applications__cell">Телефон</th>
            <th className="applications__cell">Проект</th>
            <th className="applications__cell">Комментарий</th>
            <th className="applications__cell">Статус</th>
            <th className="applications__cell">Дата</th>
            <th className="applications__cell applications__cell--actions">Действия</th>
          </tr>
        </thead>
        <tbody className="applications__body">
          {items.map((item) => (
            <tr key={item.id} className="applications__row">
              <td className="applications__cell">{item.id}</td>
              <td className="applications__cell">{item.client_name}</td>
              <td className="applications__cell">{item.phone}</td>
              <td className="applications__cell">{item.project}</td>
              <td className="applications__cell applications__cell--comment">
                {item.comment || '—'}
              </td>
              <td className="applications__cell">
                <span className={statusClass(item.status)}>{item.status}</span>
              </td>
              <td className="applications__cell">{item.created_at}</td>
              <td className="applications__cell applications__cell--actions">
                <div className="applications__actions">
                  <button
                    className="applications__action applications__action--edit"
                    type="button"
                    onClick={() => onEdit(item)}
                  >
                    Изменить
                  </button>
                  <select
                    className="applications__status-select"
                    value={item.status}
                    onChange={(e) => onStatusChange(item.id, e.target.value)}
                  >
                    {statuses.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
