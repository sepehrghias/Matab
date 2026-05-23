import { useEffect, useState } from 'react';
import api from '../api';
import { formatCurrency, getErrorMessage } from '../utils';

const initialForm = { name: '', unit: 'ml', price: '' };

export default function Drugs() {
  const [drugs, setDrugs] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDrugs();
  }, []);

  async function fetchDrugs() {
    setLoading(true);
    try {
      const response = await api.get('/api/drugs/');
      setDrugs(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت لیست داروها ممکن نشد.'));
    } finally {
      setLoading(false);
    }
  }

  function resetForm() {
    setForm(initialForm);
    setEditingId(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage('');
    setError('');

    try {
      if (editingId) {
        await api.put(`/api/drugs/${editingId}/`, form);
        setMessage('اطلاعات دارو به‌روزرسانی شد.');
      } else {
        await api.post('/api/drugs/', form);
        setMessage('داروی جدید ثبت شد.');
      }

      resetForm();
      fetchDrugs();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت یا ویرایش دارو انجام نشد.'));
    }
  }

  async function handleDelete(drugId) {
    if (!window.confirm('این دارو حذف شود؟')) {
      return;
    }

    try {
      await api.delete(`/api/drugs/${drugId}/`);
      setMessage('دارو حذف شد.');
      fetchDrugs();
    } catch (requestError) {
      setError(
        getErrorMessage(
          requestError,
          'حذف دارو انجام نشد. ممکن است این دارو در بخش‌های دیگر استفاده شده باشد.'
        )
      );
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>مدیریت داروها</h2>
          <p>ثبت، اصلاح و نگهداری فهرست داروهای مورد استفاده در کلینیک.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {message && <div className="message success">{message}</div>}

      <div className="two-column">
        <section className="surface panel">
          <h3>{editingId ? 'ویرایش دارو' : 'ثبت داروی جدید'}</h3>
          <form className="form-grid" onSubmit={handleSubmit}>
            <div className="field">
              <label htmlFor="drug-name">نام دارو</label>
              <input
                id="drug-name"
                value={form.name}
                onChange={(event) =>
                  setForm((current) => ({ ...current, name: event.target.value }))
                }
                required
              />
            </div>

            <div className="field">
              <label htmlFor="drug-unit">واحد</label>
              <select
                id="drug-unit"
                value={form.unit}
                onChange={(event) =>
                  setForm((current) => ({ ...current, unit: event.target.value }))
                }
              >
                <option value="ml">میلی‌لیتر</option>
                <option value="tablet">قرص</option>
                <option value="bottle">بطری</option>
              </select>
            </div>

            <div className="field">
              <label htmlFor="drug-price">قیمت واحد</label>
              <input
                id="drug-price"
                type="number"
                min="0"
                value={form.price}
                onChange={(event) =>
                  setForm((current) => ({ ...current, price: event.target.value }))
                }
                required
              />
            </div>

            <div className="button-row">
              <button className="primary-button" type="submit">
                {editingId ? 'ذخیره تغییرات' : 'ثبت دارو'}
              </button>
              {editingId && (
                <button className="ghost-button" type="button" onClick={resetForm}>
                  انصراف
                </button>
              )}
            </div>
          </form>
        </section>

        <section className="surface panel">
          <h3>لیست داروها</h3>
          {loading ? (
            <div className="empty-state">در حال بارگذاری...</div>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>نام</th>
                    <th>واحد</th>
                    <th>قیمت</th>
                    <th>عملیات</th>
                  </tr>
                </thead>
                <tbody>
                  {drugs.map((drug) => (
                    <tr key={drug.id}>
                      <td>{drug.name}</td>
                      <td>{drug.unit}</td>
                      <td>{formatCurrency(drug.price)}</td>
                      <td>
                        <div className="button-row">
                          <button
                            className="ghost-button"
                            type="button"
                            onClick={() => {
                              setEditingId(drug.id);
                              setForm({
                                name: drug.name,
                                unit: drug.unit,
                                price: drug.price,
                              });
                            }}
                          >
                            ویرایش
                          </button>
                          <button
                            className="danger-button"
                            type="button"
                            onClick={() => handleDelete(drug.id)}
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
          )}
        </section>
      </div>
    </div>
  );
}
