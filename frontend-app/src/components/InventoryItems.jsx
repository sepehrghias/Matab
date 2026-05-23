import { useEffect, useState } from 'react';
import api from '../api';
import { formatNumber, getErrorMessage } from '../utils';

const initialForm = { drug_id: '', warehouse_id: '', quantity: '' };

export default function InventoryItems() {
  const [items, setItems] = useState([]);
  const [drugs, setDrugs] = useState([]);
  const [warehouses, setWarehouses] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDependencies();
    fetchItems();
  }, []);

  async function fetchDependencies() {
    try {
      const [drugResponse, warehouseResponse] = await Promise.all([
        api.get('/api/drugs/'),
        api.get('/api/warehouses/'),
      ]);
      setDrugs(drugResponse.data);
      setWarehouses(warehouseResponse.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'اطلاعات پایه انبار دریافت نشد.'));
    }
  }

  async function fetchItems() {
    try {
      const response = await api.get('/api/inventory-items/');
      setItems(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت اقلام انبار انجام نشد.'));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setMessage('');

    try {
      if (editingId) {
        await api.put(`/api/inventory-items/${editingId}/`, form);
        setMessage('قلم انبار به‌روزرسانی شد.');
      } else {
        await api.post('/api/inventory-items/', form);
        setMessage('قلم انبار ثبت شد.');
      }

      setForm(initialForm);
      setEditingId(null);
      fetchItems();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ذخیره قلم انبار انجام نشد.'));
    }
  }

  async function handleDelete(itemId) {
    if (!window.confirm('این قلم انبار حذف شود؟')) {
      return;
    }

    try {
      await api.delete(`/api/inventory-items/${itemId}/`);
      fetchItems();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'حذف قلم انبار انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>اقلام انبار</h2>
          <p>موجودی هر دارو در هر انبار را ثبت و در صورت نیاز اصلاح کنید.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {message && <div className="message success">{message}</div>}

      <div className="two-column">
        <section className="surface panel">
          <h3>{editingId ? 'ویرایش قلم انبار' : 'ثبت قلم انبار'}</h3>
          <form className="form-grid" onSubmit={handleSubmit}>
            <div className="field">
              <label>دارو</label>
              <select
                value={form.drug_id}
                onChange={(event) =>
                  setForm((current) => ({ ...current, drug_id: event.target.value }))
                }
                required
              >
                <option value="">انتخاب دارو</option>
                {drugs.map((drug) => (
                  <option key={drug.id} value={drug.id}>
                    {drug.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>انبار</label>
              <select
                value={form.warehouse_id}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    warehouse_id: event.target.value,
                  }))
                }
                required
              >
                <option value="">انتخاب انبار</option>
                {warehouses.map((warehouse) => (
                  <option key={warehouse.id} value={warehouse.id}>
                    {warehouse.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label>مقدار</label>
              <input
                min="0"
                step="0.01"
                type="number"
                value={form.quantity}
                onChange={(event) =>
                  setForm((current) => ({ ...current, quantity: event.target.value }))
                }
                required
              />
            </div>

            <div className="button-row">
              <button className="primary-button" type="submit">
                {editingId ? 'ذخیره تغییرات' : 'ثبت قلم'}
              </button>
            </div>
          </form>
        </section>

        <section className="surface panel">
          <h3>لیست موجودی‌ها</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>دارو</th>
                  <th>انبار</th>
                  <th>مقدار</th>
                  <th>عملیات</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr
                    className="clickable-row"
                    key={item.id}
                    onClick={() => {
                      setEditingId(item.id);
                      setForm({
                        drug_id: item.drug.id,
                        warehouse_id: item.warehouse.id,
                        quantity: item.quantity,
                      });
                    }}
                  >
                    <td>{item.drug.name}</td>
                    <td>{item.warehouse.name}</td>
                    <td>{formatNumber(item.quantity)}</td>
                    <td>
                      <button
                        className="danger-button"
                        onClick={(event) => {
                          event.stopPropagation();
                          handleDelete(item.id);
                        }}
                        type="button"
                      >
                        حذف
                      </button>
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
