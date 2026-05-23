import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import api from '../api';
import {
  formatCurrency,
  formatDateTime,
  formatNumber,
  getErrorMessage,
} from '../utils';

export default function PatientDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [patient, setPatient] = useState(null);
  const [paymentAmount, setPaymentAmount] = useState('');
  const [showPaymentForm, setShowPaymentForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  useEffect(() => {
    fetchPatient();
  }, [id]);

  async function fetchPatient() {
    setLoading(true);
    try {
      const response = await api.get(`/api/patients/${id}/`);
      setPatient(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'اطلاعات بیمار دریافت نشد.'));
    } finally {
      setLoading(false);
    }
  }

  async function handlePayDebt(event) {
    event.preventDefault();
    setError('');
    setMessage('');

    try {
      const response = await api.post(`/api/patients/${id}/pay-debt/`, {
        amount: paymentAmount,
      });
      setMessage(
        `پرداخت ثبت شد. مانده بدهی بیمار: ${formatCurrency(
          response.data.remaining_patient_debt
        )}`
      );
      setPaymentAmount('');
      setShowPaymentForm(false);
      fetchPatient();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت پرداخت انجام نشد.'));
    }
  }

  async function handleDelete() {
    if (!window.confirm('این بیمار حذف شود؟')) {
      return;
    }

    try {
      await api.delete(`/api/patients/${id}/`);
      navigate('/patients');
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'حذف بیمار انجام نشد.'));
    }
  }

  if (loading) {
    return <div className="empty-state">در حال بارگذاری...</div>;
  }

  if (!patient) {
    return <div className="message error">بیمار یافت نشد.</div>;
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>
            {patient.first_name} {patient.last_name}
          </h2>
          <p>نمای کامل پرونده، وضعیت مالی و اطلاعات درمانی بیمار.</p>
        </div>
        <div className="button-row">
          <Link className="ghost-button" to={`/patients/edit/${patient.id}`}>
            ویرایش
          </Link>
          <button className="danger-button" onClick={handleDelete} type="button">
            حذف
          </button>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {message && <div className="message success">{message}</div>}

      <section className="surface panel">
        <div className="detail-grid">
          <div className="detail-item">
            <strong>شماره پرونده</strong>
            <span>{patient.file_number}</span>
          </div>
          <div className="detail-item">
            <strong>کد ملی</strong>
            <span>{patient.national_code}</span>
          </div>
          <div className="detail-item">
            <strong>دارو</strong>
            <span>{patient.drug_name}</span>
          </div>
          <div className="detail-item">
            <strong>دوز مصرفی</strong>
            <span>{formatNumber(patient.dosage)}</span>
          </div>
          <div className="detail-item">
            <strong>تلفن</strong>
            <span>{patient.phone || '-'}</span>
          </div>
          <div className="detail-item">
            <strong>تلفن دوم</strong>
            <span>{patient.phone2 || '-'}</span>
          </div>
          <div className="detail-item">
            <strong>آخرین مراجعه</strong>
            <span>{formatDateTime(patient.last_visit)}</span>
          </div>
          <div className="detail-item">
            <strong>وضعیت</strong>
            <span
              className={`status-badge ${patient.active ? 'active' : 'inactive'}`}
            >
              {patient.active ? 'فعال' : 'غیرفعال'}
            </span>
          </div>
          <div className="detail-item">
            <strong>بدهی فعلی</strong>
            <span className={`status-badge ${Number(patient.debt) > 0 ? 'debt' : 'active'}`}>
              {formatCurrency(patient.debt)}
            </span>
          </div>
        </div>
      </section>

      <section className="surface panel">
        <div className="page-header">
          <div>
            <h2>پرداخت بدهی</h2>
            <p>پرداخت باید مثبت باشد و از مقدار بدهی فعلی بیشتر ثبت نشود.</p>
          </div>
          <button
            className="primary-button"
            disabled={Number(patient.debt) <= 0}
            onClick={() => setShowPaymentForm((current) => !current)}
            type="button"
          >
            {showPaymentForm ? 'بستن فرم' : 'پرداخت بدهی'}
          </button>
        </div>

        {showPaymentForm && (
          <form className="inline-fields" onSubmit={handlePayDebt}>
            <div className="field">
              <label>مبلغ پرداختی</label>
              <input
                min="1"
                step="1"
                type="number"
                value={paymentAmount}
                onChange={(event) => setPaymentAmount(event.target.value)}
                required
              />
            </div>
            <div className="button-row">
              <button className="secondary-button" type="submit">
                ثبت پرداخت
              </button>
              <button
                className="ghost-button"
                onClick={() => setShowPaymentForm(false)}
                type="button"
              >
                انصراف
              </button>
            </div>
          </form>
        )}
      </section>
    </div>
  );
}
