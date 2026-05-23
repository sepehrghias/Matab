import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../api';
import {
  formatCurrency,
  formatDateTime,
  formatNumber,
  getErrorMessage,
} from '../utils';

export default function InventoryTransactionDetail() {
  const { id } = useParams();
  const [transaction, setTransaction] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchTransaction();
  }, [id]);

  async function fetchTransaction() {
    try {
      const response = await api.get(`/api/inventory-transactions/${id}/`);
      setTransaction(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'جزئیات تراکنش دریافت نشد.'));
    }
  }

  if (error) {
    return <div className="message error">{error}</div>;
  }

  if (!transaction) {
    return <div className="empty-state">در حال بارگذاری...</div>;
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>جزئیات تراکنش انبار</h2>
          <p>این بخش فقط برای مشاهده است و امکان ویرایش یا حذف ندارد.</p>
        </div>
        <Link className="ghost-button" to="/inventory-transactions">
          بازگشت
        </Link>
      </div>

      <section className="surface panel">
        <div className="detail-grid">
          <div className="detail-item"><strong>دارو</strong><span>{transaction.drug.name}</span></div>
          <div className="detail-item"><strong>انبار</strong><span>{transaction.warehouse.name}</span></div>
          <div className="detail-item"><strong>نوع تراکنش</strong><span>{transaction.transaction_type}</span></div>
          <div className="detail-item"><strong>مقدار</strong><span>{formatNumber(transaction.quantity)}</span></div>
          <div className="detail-item"><strong>قیمت واحد</strong><span>{formatCurrency(transaction.unit_price)}</span></div>
          <div className="detail-item"><strong>مبلغ کل</strong><span>{formatCurrency(transaction.total_price)}</span></div>
          <div className="detail-item"><strong>پرداختی</strong><span>{formatCurrency(transaction.paid_amount)}</span></div>
          <div className="detail-item"><strong>مانده بدهی</strong><span>{formatCurrency(transaction.remaining_debt)}</span></div>
          <div className="detail-item"><strong>ثبت‌کننده</strong><span>{transaction.created_by || '-'}</span></div>
          <div className="detail-item"><strong>بیمار</strong><span>{transaction.patient ? `${transaction.patient.first_name} ${transaction.patient.last_name}` : '-'}</span></div>
          <div className="detail-item"><strong>توضیحات</strong><span>{transaction.reason || '-'}</span></div>
          <div className="detail-item"><strong>زمان ثبت</strong><span>{formatDateTime(transaction.created_at)}</span></div>
        </div>
      </section>
    </div>
  );
}
