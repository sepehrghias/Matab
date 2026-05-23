import { NavLink, useNavigate } from 'react-router-dom';
import api from '../api';

const sections = [
  {
    title: 'عملیات روزانه',
    links: [
      { to: '/', label: 'پیشخوان' },
      { to: '/patients', label: 'بیماران' },
      { to: '/drugs', label: 'داروها' },
      { to: '/prescriptions', label: 'نسخه‌ها' },
      { to: '/prescriptions/new', label: 'ثبت نسخه و تحویل' },
    ],
  },
  {
    title: 'انبار',
    links: [
      { to: '/warehouses', label: 'انبارها' },
      { to: '/inventory-items', label: 'اقلام انبار' },
      { to: '/inventory-transactions', label: 'تراکنش‌های انبار' },
      { to: '/inventory-add-stock', label: 'خرید و افزایش موجودی' },
    ],
  },
  {
    title: 'مالی',
    links: [
      { to: '/finance/summary', label: 'خلاصه مالی' },
      { to: '/finance/monthly-income', label: 'درآمد ماهانه' },
    ],
  },
];

export default function Layout({ children }) {
  const navigate = useNavigate();
  const username = localStorage.getItem('username') || 'کاربر سیستم';

  async function handleLogout() {
    try {
      await api.post('/account/logout/');
    } catch (error) {
      // حذف توکن از سمت مرورگر برای خروج کافی است.
    } finally {
      localStorage.removeItem('token');
      localStorage.removeItem('username');
      navigate('/login');
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <h1>کلینیک مطب</h1>
          <p>{username}</p>
        </div>

        {sections.map((section) => (
          <div className="sidebar-section" key={section.title}>
            <div className="sidebar-section-title">{section.title}</div>
            {section.links.map((link) => (
              <NavLink
                key={link.to}
                className={({ isActive }) =>
                  `nav-link${isActive ? ' active' : ''}`
                }
                to={link.to}
              >
                {link.label}
              </NavLink>
            ))}
          </div>
        ))}

        <button className="danger-button logout-button" onClick={handleLogout}>
          خروج از سیستم
        </button>
      </aside>

      <main className="main-area">{children}</main>
    </div>
  );
}
