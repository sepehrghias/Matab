import { useEffect, useState } from 'react';
import api from '../api';
import { formatCurrency, getErrorMessage } from '../utils';

const initialForm = {
  patient: '',
  drug: '',
  amount: '',
  warehouse: '',
  unit_price: '',
  paid_amount: '',
  next_visit_date: '',
};

export default function CreatePrescription() {
  const [form, setForm] = useState(initialForm);
  const [patients, setPatients] = useState([]);
  const [drugs, setDrugs] = useState([]);
  const [warehouses, setWarehouses] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDependencies();
  }, []);

  async function fetchDependencies() {
    try {
      const [patientResponse, drugResponse, warehouseResponse] = await Promise.all([
        api.get('/api/patients/', { params: { page_size: 100 } }),
        api.get('/api/drugs/'),
        api.get('/api/warehouses/'),
      ]);
      setPatients(patientResponse.data.results || []);
      setDrugs(drugResponse.data);
      setWarehouses(warehouseResponse.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'اطلاعات پایه نسخه دریافت نشد.'));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    try {
      const response = await api.post('/api/prescriptions/create-and-deliver/', form);
      setResult(response.data);
      setForm(initialForm);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت نسخه و تحویل دارو انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>ثبت نسخه و تحویل دارو</h2>
          <p>
            نسخه پزشک و اطلاعات مالی فروش در یک فرم مشترک ثبت می‌شوند تا هم موجودی
            کم شود و هم بدهی بیمار به‌روزرسانی گردد.
          </p>
        </div>
      </div>

      {error && <div className="message error">{error}</div>}
      {result && (
        <div className="message success">
          نسخه ثبت شد. مبلغ کل {formatCurrency(result.total_price)} و مانده بدهی
          {` ${formatCurrency(result.remaining_debt)}`} است.
        </div>
      )}

      <section className="surface panel">
        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="field">
            <label>بیمار</label>
            <select
              value={form.patient}
              onChange={(event) =>
                setForm((current) => ({ ...current, patient: event.target.value }))
              }
              required
            >
              <option value="">انتخاب بیمار</option>
              {patients.map((patient) => (
                <option key={patient.id} value={patient.id}>
                  {patient.first_name} {patient.last_name}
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
            <label>مقدار نسخه</label>
            <input
              min="0.01"
              step="0.01"
              type="number"
              value={form.amount}
              onChange={(event) =>
                setForm((current) => ({ ...current, amount: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>قیمت فروش واحد</label>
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
            <label>مبلغ پرداختی</label>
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
            <label>تاریخ مراجعه بعدی</label>
            <input
              type="date"
              value={form.next_visit_date}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  next_visit_date: event.target.value,
                }))
              }
            />
          </div>

          <div className="button-row">
            <button className="primary-button" type="submit">
              ثبت نسخه و تحویل
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
