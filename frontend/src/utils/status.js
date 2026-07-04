export const STATUS_MODIFIERS = {
  'Новая': 'status--new',
  'В обработке': 'status--processing',
  'Назначена встреча': 'status--meeting',
  'Договор заключен': 'status--contract',
  'Отказ': 'status--rejected',
};

export function statusClass(status) {
  return `status ${STATUS_MODIFIERS[status] || 'status--default'}`;
}
