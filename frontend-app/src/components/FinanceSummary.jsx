import { useState } from 'react';
import api from '../api';
import { formatCurrency, getErrorMessage } from '../utils';

function buildParams(form) {
  if (form.period === 'daily') {
    return { period: 'daily', date: form.date };
  }
  if (form.period === 'monthly') {
    return { period: 'monthly', year: form.year, month: form.month };
  }
  return { period: 'yearly', year: form.year };
}

export default function FinanceSummary() {
  const today = new Date().toISOString().slice(0, 10);
  const [form, setForm] = useState({
    period: 'daily',
    date: today,
    year: String(new Date().getFullYear()),
    month: String(new Date().getMonth() + 1),
  });
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    try {
      const response = await api.get('/api/finance/summary/', {
        params: buildParams(form),
      });
      setSummary(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت خلاصه مالی انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>خلاصه مالی</h2>
          <p>انتخاب بازه روزانه، ماهانه یا سالانه برای بررسی درآمد، هزینه و سود.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        <form className="toolbar" onSubmit={handleSubmit}>
          <div className="field">
            <label>بازه</label>
            <select
              value={form.period}
              onChange={(event) =>
                setForm((current) => ({ ...current, period: event.target.value }))
              }
            >
              <option value="daily">روزانه</option>
              <option value="monthly">ماهانه</option>
              <option value="yearly">سالانه</option>
            </select>
          </div>

          {form.period === 'daily' && (
            <div className="field">
              <label>تاریخ</label>
              <input
                type="date"
                value={form.date}
                onChange={(event) =>
                  setForm((current) => ({ ...current, date: event.target.value }))
                }
              />
            </div>
          )}

          {form.period !== 'daily' && (
            <div className="field">
              <label>سال</label>
              <input
                type="number"
                value={form.year}
                onChange={(event) =>
                  setForm((current) => ({ ...current, year: event.target.value }))
                }
              />
            </div>
          )}

          {form.period === 'monthly' && (
            <div className="field">
              <label>ماه</label>
              <input
                max="12"
                min="1"
                type="number"
                value={form.month}
                onChange={(event) =>
                  setForm((current) => ({ ...current, month: event.target.value }))
                }
              />
            </div>
          )}

          <button className="secondary-button" type="submit">
            نمایش گزارش
          </button>
        </form>
      </section>

      {summary && (
        <section className="summary-cards">
          <div className="surface stat-card">
            <strong>درآمد</strong>
            <span>{formatCurrency(summary.revenue)}</span>
          </div>
          <div className="surface stat-card">
            <strong>هزینه</strong>
            <span>{formatCurrency(summary.cost)}</span>
          </div>
          <div className="surface stat-card">
            <strong>سود</strong>
            <span>{formatCurrency(summary.profit)}</span>
          </div>
        </section>
      )}
    </div>
  );
}
