import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../api';
import { getErrorMessage } from '../utils';

export default function Login() {
  const [form, setForm] = useState({ username: '', password: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await api.post('/account/login/', form);
      localStorage.setItem('token', response.data.token);
      localStorage.setItem('username', form.username);
      navigate('/');
    } catch (requestError) {
      setError(getErrorMessage(requestError, 'نام کاربری یا رمز عبور اشتباه است.'));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-grid">
      <section className="auth-side">
        <div>
          <h1>مطب</h1>
          <p>
            مدیریت یکپارچه بیماران، انبار، نسخه‌ها و جریان مالی کلینیک در یک فضای
            کاری روشن و سریع.
          </p>
        </div>
        <div className="surface panel">
          <strong>جریان اصلی سیستم</strong>
          <p className="muted">
            ثبت بیمار، تحویل دارو از نسخه، به‌روزرسانی بدهی، کنترل موجودی و گزارش
            درآمد در یک چرخه به هم پیوسته.
          </p>
        </div>
      </section>

      <section className="surface auth-card">
        <div>
          <h2>ورود به حساب</h2>
          <p>برای ادامه وارد پنل مدیریت کلینیک شوید.</p>
        </div>

        {error && <div className="message error">{error}</div>}

        <form className="form-grid" onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="username">نام کاربری</label>
            <input
              id="username"
              value={form.username}
              onChange={(event) =>
                setForm((current) => ({ ...current, username: event.target.value }))
              }
              required
            />
          </div>

          <div className="field">
            <label htmlFor="password">رمز عبور</label>
            <input
              id="password"
              type="password"
              value={form.password}
              onChange={(event) =>
                setForm((current) => ({ ...current, password: event.target.value }))
              }
              required
            />
          </div>

          <div className="button-row">
            <button className="primary-button" type="submit" disabled={loading}>
              {loading ? 'در حال ورود...' : 'ورود'}
            </button>
            <Link className="ghost-button" to="/register">
              ثبت حساب جدید
            </Link>
          </div>
        </form>
      </section>
    </div>
  );
}
