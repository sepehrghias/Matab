import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import api from '../api';
import { buildPatientPayload, getErrorMessage } from '../utils';

const initialForm = {
  first_name: '',
  last_name: '',
  drug: '',
  phone: '',
  phone2: '',
  national_code: '',
  file_number: '',
  last_visit: '',
  dosage: '',
  active: true,
};

export default function PatientForm() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [drugs, setDrugs] = useState([]);
  const [loading, setLoading] = useState(Boolean(id));
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDrugs();
    if (id) {
      fetchPatient();
    }
  }, [id]);

  async function fetchDrugs() {
    try {
      const response = await api.get('/api/drugs/');
      setDrugs(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت داروها انجام نشد.'));
    }
  }

  async function fetchPatient() {
    setLoading(true);
    try {
      const response = await api.get(`/api/patients/${id}/`);
      setForm({
        first_name: response.data.first_name || '',
        last_name: response.data.last_name || '',
        drug: response.data.drug || '',
        phone: response.data.phone || '',
        phone2: response.data.phone2 || '',
        national_code: response.data.national_code || '',
        file_number: response.data.file_number || '',
        last_visit: response.data.last_visit
          ? response.data.last_visit.slice(0, 16)
          : '',
        dosage: response.data.dosage || '',
        active: response.data.active,
      });
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'اطلاعات بیمار دریافت نشد.'));
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError('');

    try {
      const payload = buildPatientPayload(form);
      if (id) {
        await api.put(`/api/patients/${id}/`, payload);
        navigate(`/patients/${id}`);
      } else {
        await api.post('/api/patients/', payload);
        navigate('/patients');
      }
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ثبت اطلاعات بیمار انجام نشد.'));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return <div className="empty-state">در حال بارگذاری...</div>;
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>{id ? 'ویرایش بیمار' : 'ثبت بیمار جدید'}</h2>
          <p>فیلدهای ضروری را کامل کنید و در صورت نیاز اطلاعات تکمیلی را هم ثبت کنید.</p>
        </div>
        <Link className="ghost-button" to="/patients">
          بازگشت به لیست
        </Link>
      </div>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="field">
            <label>نام</label>
            <input
              value={form.first_name}
              onChange={(event) =>
                setForm((current) => ({ ...current, first_name: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>نام خانوادگی</label>
            <input
              value={form.last_name}
              onChange={(event) =>
                setForm((current) => ({ ...current, last_name: event.target.value }))
              }
              required
            />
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
            <label>کد ملی</label>
            <input
              value={form.national_code}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  national_code: event.target.value,
                }))
              }
              required
            />
          </div>

          <div className="field">
            <label>شماره پرونده</label>
            <input
              value={form.file_number}
              onChange={(event) =>
                setForm((current) => ({ ...current, file_number: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>دوز مصرفی</label>
            <input
              type="number"
              step="0.01"
              value={form.dosage}
              onChange={(event) =>
                setForm((current) => ({ ...current, dosage: event.target.value }))
              }
            />
          </div>

          <div className="field">
            <label>تلفن</label>
            <input
              value={form.phone}
              onChange={(event) =>
                setForm((current) => ({ ...current, phone: event.target.value }))
              }
            />
          </div>

          <div className="field">
            <label>تلفن دوم</label>
            <input
              value={form.phone2}
              onChange={(event) =>
                setForm((current) => ({ ...current, phone2: event.target.value }))
              }
            />
          </div>

          <div className="field">
            <label>آخرین مراجعه</label>
            <input
              type="datetime-local"
              value={form.last_visit}
              onChange={(event) =>
                setForm((current) => ({ ...current, last_visit: event.target.value }))
              }
            />
          </div>

          <label className="field checkbox">
            <input
              checked={form.active}
              onChange={(event) =>
                setForm((current) => ({ ...current, active: event.target.checked }))
              }
              type="checkbox"
            />
            <span>بیمار فعال است</span>
          </label>

          <div className="button-row">
            <button className="primary-button" disabled={submitting} type="submit">
              {submitting ? 'در حال ذخیره...' : id ? 'ذخیره تغییرات' : 'ثبت بیمار'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
