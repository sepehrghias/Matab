import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../api';
import { formatNumber, getErrorMessage } from '../utils';

export default function Patients() {
  const [patients, setPatients] = useState([]);
  const [search, setSearch] = useState('');
  const [activeFilter, setActiveFilter] = useState('');
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [nextPage, setNextPage] = useState(false);
  const [previousPage, setPreviousPage] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    fetchPatients(search, page);
  }, [page, activeFilter]);

  async function fetchPatients(searchValue = search, pageValue = page) {
    setLoading(true);
    setError('');

    try {
      const params = { page: pageValue };
      if (searchValue.trim()) {
        params.search = searchValue.trim();
      }
      if (activeFilter) {
        params.active = activeFilter;
      }

      const response = await api.get('/api/patients/', { params });
      setPatients(response.data.results);
      setCount(response.data.count);
      setNextPage(Boolean(response.data.next));
      setPreviousPage(Boolean(response.data.previous));
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'دریافت بیماران ممکن نشد.'));
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(patientId) {
    if (!window.confirm('این بیمار حذف شود؟')) {
      return;
    }

    try {
      await api.delete(`/api/patients/${patientId}/`);
      fetchPatients();
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'حذف بیمار انجام نشد.'));
    }
  }

  function handleSearchSubmit(event) {
    event.preventDefault();
    setPage(1);
    fetchPatients(search, 1);
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>مدیریت بیماران</h2>
          <p>
            جست‌وجو بر اساس نام، نام خانوادگی، شماره پرونده یا نام دارو و مشاهده
            ۲۰ بیمار در هر صفحه.
          </p>
        </div>
        <Link className="primary-button" to="/patients/new">
          ثبت بیمار جدید
        </Link>
      </div>

      <section className="surface panel">
        <form className="toolbar" onSubmit={handleSearchSubmit}>
          <div className="field">
            <label htmlFor="patient-search">جست‌وجو</label>
            <input
              id="patient-search"
              placeholder="نام، نام خانوادگی، پرونده یا دارو"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <div className="field">
            <label htmlFor="patient-active">وضعیت</label>
            <select
              id="patient-active"
              value={activeFilter}
              onChange={(event) => {
                setActiveFilter(event.target.value);
                setPage(1);
              }}
            >
              <option value="">همه</option>
              <option value="true">فعال</option>
              <option value="false">غیرفعال</option>
            </select>
          </div>

          <div className="field">
            <label>تعداد کل</label>
            <div className="number-chip">{formatNumber(count)} بیمار</div>
          </div>

          <button className="secondary-button" type="submit">
            اعمال جست‌وجو
          </button>
        </form>
      </section>

      {error && <div className="message error">{error}</div>}

      <section className="surface panel">
        {loading ? (
          <div className="empty-state">در حال بارگذاری...</div>
        ) : patients.length === 0 ? (
          <div className="empty-state">بیماری با این فیلتر پیدا نشد.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>نام</th>
                  <th>نام خانوادگی</th>
                  <th>دوز</th>
                  <th>دارو</th>
                  <th>کد ملی</th>
                  <th>وضعیت</th>
                  <th>عملیات</th>
                </tr>
              </thead>
              <tbody>
                {patients.map((patient) => (
                  <tr
                    className="clickable-row"
                    key={patient.id}
                    onClick={() => navigate(`/patients/${patient.id}`)}
                  >
                    <td>{patient.first_name}</td>
                    <td>{patient.last_name}</td>
                    <td>{formatNumber(patient.dosage)}</td>
                    <td>{patient.drug_name}</td>
                    <td>{patient.national_code}</td>
                    <td>
                      <span
                        className={`status-badge ${
                          patient.active ? 'active' : 'inactive'
                        }`}
                      >
                        {patient.active ? 'فعال' : 'غیرفعال'}
                      </span>
                    </td>
                    <td>
                      <button
                        className="danger-button"
                        type="button"
                        onClick={(event) => {
                          event.stopPropagation();
                          handleDelete(patient.id);
                        }}
                      >
                        حذف
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div className="pagination-row">
          <button
            className="ghost-button"
            disabled={!previousPage}
            onClick={() => setPage((current) => Math.max(1, current - 1))}
            type="button"
          >
            صفحه قبل
          </button>
          <div className="number-chip">صفحه {formatNumber(page)}</div>
          <button
            className="ghost-button"
            disabled={!nextPage}
            onClick={() => setPage((current) => current + 1)}
            type="button"
          >
            صفحه بعد
          </button>
        </div>
      </section>
    </div>
  );
}
