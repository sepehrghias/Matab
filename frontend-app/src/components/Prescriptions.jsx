import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { formatDate, formatDateTime, formatNumber, getErrorMessage } from '../utils';

export default function Prescriptions() {
  const [prescriptions, setPrescriptions] = useState([]);
  const [patients, setPatients] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPatients();
    fetchPrescriptions();
  }, []);

  async function fetchPatients() {
    try {
      const response = await api.get('/api/patients/', { params: { page_size: 100 } });
      setPatients(response.data.results || []);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت بیماران انجام نشد.'));
    }
  }

  async function fetchPrescriptions(patientId = selectedPatient) {
    try {
      const response = patientId
        ? await api.get(`/api/prescriptions/by-patient/${patientId}/`)
        : await api.get('/api/prescriptions/');
      setPrescriptions(response.data);
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت نسخه‌ها انجام نشد.'));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>نسخه‌ها</h2>
          <p>لیست نسخه‌های ثبت‌شده و فیلتر آن‌ها بر اساس بیمار.</p>
        </div>
        <Link className="primary-button" to="/prescriptions/new">
          ثبت نسخه و تحویل
        </Link>
      </div>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        <div className="toolbar">
          <div className="field">
            <label>فیلتر بر اساس بیمار</label>
            <select
              value={selectedPatient}
              onChange={(event) => setSelectedPatient(event.target.value)}
            >
              <option value="">همه بیماران</option>
              {patients.map((patient) => (
                <option key={patient.id} value={patient.id}>
                  {patient.first_name} {patient.last_name}
                </option>
              ))}
            </select>
          </div>

          <div className="button-row">
            <button
              className="secondary-button"
              onClick={() => fetchPrescriptions(selectedPatient)}
              type="button"
            >
              اعمال فیلتر
            </button>
            <button
              className="ghost-button"
              onClick={() => {
                setSelectedPatient('');
                fetchPrescriptions('');
              }}
              type="button"
            >
              پاک کردن
            </button>
          </div>
        </div>
      </section>

      <section className="surface panel">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>بیمار</th>
                <th>دارو</th>
                <th>مقدار</th>
                <th>مراجعه بعدی</th>
                <th>زمان ثبت</th>
              </tr>
            </thead>
            <tbody>
              {prescriptions.map((prescription) => {
                const patientLabel = patients.find(
                  (patient) => patient.id === prescription.patient
                );

                return (
                  <tr key={prescription.id}>
                    <td>
                      {patientLabel
                        ? `${patientLabel.first_name} ${patientLabel.last_name}`
                        : prescription.patient_name || prescription.patient}
                    </td>
                    <td>{prescription.drug_name || prescription.drug}</td>
                    <td>{formatNumber(prescription.amount)}</td>
                    <td>{formatDate(prescription.next_visit_date)}</td>
                    <td>{formatDateTime(prescription.created_at)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
