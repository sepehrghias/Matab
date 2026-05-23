import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { formatCurrency, formatDateTime, formatNumber, getErrorMessage } from '../utils';

export default function InventoryTransactions() {
  const [transactions, setTransactions] = useState([]);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchTransactions();
  }, []);

  async function fetchTransactions() {
    try {
      const response = await api.get('/api/inventory-transactions/');
      setTransactions(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت تراکنش‌های انبار انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>تراکنش‌های انبار</h2>
          <p>نمایش خریدها و تحویل‌های ثبت‌شده در سیستم با کلیک برای مشاهده جزئیات کامل.</p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>دارو</th>
                <th>انبار</th>
                <th>نوع</th>
                <th>مقدار</th>
                <th>زمان</th>
                <th>مبلغ کل</th>
                <th>پرداختی</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((transaction) => (
                <tr
                  className="clickable-row"
                  key={transaction.id}
                  onClick={() => navigate(`/inventory-transactions/${transaction.id}`)}
                >
                  <td>{transaction.drug.name}</td>
                  <td>{transaction.warehouse.name}</td>
                  <td>{transaction.transaction_type}</td>
                  <td>{formatNumber(transaction.quantity)}</td>
                  <td>{formatDateTime(transaction.created_at)}</td>
                  <td>{formatCurrency(transaction.total_price)}</td>
                  <td>{formatCurrency(transaction.paid_amount)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
