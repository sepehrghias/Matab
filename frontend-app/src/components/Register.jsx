import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../api';
import { getErrorMessage } from '../utils';

export default function Register() {
  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await api.post('/account/register/', form);
      localStorage.setItem('token', response.data.token);
      localStorage.setItem('username', response.data.username);
      navigate('/');
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'ساخت حساب کاربری انجام نشد.'));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-grid">
      <section className="auth-side">
        <div>
          <h1>ثبت حساب جدید</h1>
          <p>
            برای شروع کار با سامانه کلینیک، یک حساب کاربری بسازید و وارد پنل اصلی
            شوید.
          </p>
        </div>
      </section>

      <section className="surface auth-card">
        <div>
          <h2>ایجاد حساب</h2>
          <p>نام کاربری، ایمیل و رمز عبور را وارد کنید.</p>
        </div>

        {error && <div className="message error">{error}</div>}

        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="field">
            <label>نام کاربری</label>
            <input
              value={form.username}
              onChange={(event) =>
                setForm((current) => ({ ...current, username: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label>ایمیل</label>
            <input
              type="email"
              value={form.email}
              onChange={(event) =>
                setForm((current) => ({ ...current, email: event.target.value }))
              }
            />
          </div>

          <div className="field">
            <label>رمز عبور</label>
            <input
              type="password"
              value={form.password}
              onChange={(event) =>
                setForm((current) => ({ ...current, password: event.target.value }))
              }
              required
            />
          </div>

          <div className="button-row">
            <button className="primary-button" disabled={loading} type="submit">
              {loading ? 'در حال ثبت...' : 'ثبت حساب'}
            </button>
            <Link className="ghost-button" to="/login">
              بازگشت به ورود
            </Link>
          </div>
        </form>
      </section>
    </div>
  );
}
