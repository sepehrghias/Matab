import { useState } from 'react';
import api from '../api';
import { formatCurrency, getErrorMessage } from '../utils';

export default function MonthlyIncome() {
  const [year, setYear] = useState(String(new Date().getFullYear()));
  const [report, setReport] = useState(null);
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    try {
      const response = await api.get('/api/finance/monthly-income/', {
        params: { year },
      });
      setReport(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت گزارش ماهانه انجام نشد.'));
    }
  }

  const maxProfit = Math.max(
    ...(report?.months.map((item) => Number(item.profit)) || [1]),
    1
  );

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>درآمد ماهانه</h2>
          <p>نمای ماه‌به‌ماه درآمد، هزینه و سود در قالب جدول و نمودار ستونی.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        <form className="toolbar" onSubmit={handleSubmit}>
          <div className="field">
            <label>سال</label>
            <input
              type="number"
              value={year}
              onChange={(event) => setYear(event.target.value)}
            />
          </div>
          <button className="secondary-button" type="submit">
            نمایش گزارش
          </button>
        </form>
      </section>

      {report && (
        <>
          <section className="surface panel">
            <div className="chart">
              {report.months.map((month) => (
                <div className="chart-bar" key={month.month}>
                  <div
                    className="chart-bar-visual"
                    style={{
                      height: `${Math.max(
                        (Number(month.profit) / maxProfit) * 220,
                        24
                      )}px`,
                    }}
                  />
                  <div className="chart-bar-value">{formatCurrency(month.profit)}</div>
                  <div className="chart-bar-label">ماه {month.month}</div>
                </div>
              ))}
            </div>
          </section>

          <section className="surface panel">
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>ماه</th>
                    <th>درآمد</th>
                    <th>هزینه</th>
                    <th>سود</th>
                  </tr>
                </thead>
                <tbody>
                  {report.months.map((month) => (
                    <tr key={month.month}>
                      <td>{month.month}</td>
                      <td>{formatCurrency(month.revenue)}</td>
                      <td>{formatCurrency(month.cost)}</td>
                      <td>{formatCurrency(month.profit)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </>
      )}
    </div>
  );
}
