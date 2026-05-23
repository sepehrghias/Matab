import { useEffect, useState } from 'react';
import api from '../api';
import { formatCurrency, getErrorMessage } from '../utils';

const initialForm = {
  warehouse: '',
  drug: '',
  quantity: '',
  unit_price: '',
  paid_amount: '',
  reason: '',
};

export default function AddStock() {
  const [form, setForm] = useState(initialForm);
  const [drugs, setDrugs] = useState([]);
  const [warehouses, setWarehouses] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDependencies();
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
      setError(getErrorMessage(requestError, 'اطلاعات پایه خرید دریافت نشد.'));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    try {
      const response = await api.post('/api/inventory-operations/add-stock/', form);
      setResult(response.data);
      setForm(initialForm);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت خرید و افزایش موجودی انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>خرید و افزایش موجودی</h2>
          <p>فرم اختصاصی ثبت خرید دارو از تامین‌کننده و افزایش موجودی انبار.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {result && (
        <div className="message success">
          خرید ثبت شد. مبلغ کل {formatCurrency(result.total_price)} و مانده بدهی
          {` ${formatCurrency(result.remaining_debt)}`} است.
        </div>
      )}

      <section className="surface panel">
        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="field">
            <label>انبار</label>
            <select
              value={form.warehouse}
              onChange={(event) =>
                setForm((current) => ({ ...current, warehouse: event.target.value }))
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
            <label>دارو</label>
            <select
              value={form.drug}
              onChange={(event) =>
                setForm((current) => ({ ...current, drug: event.target.value }))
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
            <label>مقدار</label>
            <input
              min="0.01"
              step="0.01"
              type="number"
              value={form.quantity}
              onChange={(event) =>
                setForm((current) => ({ ...current, quantity: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>قیمت واحد خرید</label>
            <input
              min="0"
              step="1"
              type="number"
              value={form.unit_price}
              onChange={(event) =>
                setForm((current) => ({ ...current, unit_price: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>مبلغ پرداخت‌شده</label>
            <input
              min="0"
              step="1"
              type="number"
              value={form.paid_amount}
              onChange={(event) =>
                setForm((current) => ({ ...current, paid_amount: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>توضیحات</label>
            <textarea
              value={form.reason}
              onChange={(event) =>
                setForm((current) => ({ ...current, reason: event.target.value }))
              }
            />
          </div>

          <div className="button-row">
            <button className="primary-button" type="submit">
              ثبت خرید
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
