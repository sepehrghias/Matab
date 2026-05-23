import { useEffect, useState } from 'react';
import api from '../api';
import { getErrorMessage } from '../utils';

const initialForm = { name: '', location: '' };

export default function Warehouses() {
  const [warehouses, setWarehouses] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  useEffect(() => {
    fetchWarehouses();
  }, []);

  async function fetchWarehouses() {
    try {
      const response = await api.get('/api/warehouses/');
      setWarehouses(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت انبارها انجام نشد.'));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setMessage('');

    try {
      if (editingId) {
        await api.put(`/api/warehouses/${editingId}/`, form);
        setMessage('اطلاعات انبار به‌روزرسانی شد.');
      } else {
        await api.post('/api/warehouses/', form);
        setMessage('انبار جدید ثبت شد.');
      }

      setForm(initialForm);
      setEditingId(null);
      fetchWarehouses();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت انبار انجام نشد.'));
    }
  }

  async function handleDelete(warehouseId) {
    if (!window.confirm('این انبار حذف شود؟')) {
      return;
    }

    try {
      await api.delete(`/api/warehouses/${warehouseId}/`);
      fetchWarehouses();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'حذف انبار انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>انبارها</h2>
          <p>تعریف، اصلاح و حذف انبارهایی که خرید و تحویل دارو در آن‌ها ثبت می‌شود.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {message && <div className="message success">{message}</div>}

      <div className="two-column">
        <section className="surface panel">
          <h3>{editingId ? 'ویرایش انبار' : 'ثبت انبار'}</h3>
          <form className="form-grid" onSubmit={handleSubmit}>
            <div className="field">
              <label>نام انبار</label>
              <input
                value={form.name}
                onChange={(event) =>
                  setForm((current) => ({ ...current, name: event.target.value }))
                }
                required
              />
            </div>
            <div className="field">
              <label>محل انبار</label>
              <input
                value={form.location}
                onChange={(event) =>
                  setForm((current) => ({ ...current, location: event.target.value }))
                }
              />
            </div>
            <div className="button-row">
              <button className="primary-button" type="submit">
                {editingId ? 'ذخیره تغییرات' : 'ثبت انبار'}
              </button>
            </div>
          </form>
        </section>

        <section className="surface panel">
          <h3>فهرست انبارها</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>نام</th>
                  <th>محل</th>
                  <th>عملیات</th>
                </tr>
              </thead>
              <tbody>
                {warehouses.map((warehouse) => (
                  <tr key={warehouse.id}>
                    <td>{warehouse.name}</td>
                    <td>{warehouse.location || '-'}</td>
                    <td>
                      <div className="button-row">
                        <button
                          className="ghost-button"
                          onClick={() => {
                            setEditingId(warehouse.id);
                            setForm({
                              name: warehouse.name,
                              location: warehouse.location || '',
                            });
                          }}
                          type="button"
                        >
                          ویرایش
                        </button>
                        <button
                          className="danger-button"
                          onClick={() => handleDelete(warehouse.id)}
                          type="button"
                        >
                          حذف
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
