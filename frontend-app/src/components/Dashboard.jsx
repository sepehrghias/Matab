import { Link } from 'react-router-dom';

export default function Dashboard() {
  const stats = [
    { label: 'بیمار و پرونده', value: 'مدیریت سریع', note: 'جست‌وجو، ویرایش و ثبت بدهی' },
    { label: 'انبار و خرید', value: 'کنترل موجودی', note: 'افزایش موجودی و پایش تراکنش‌ها' },
    { label: 'نسخه و تحویل', value: 'عملیات متصل', note: 'کاهش موجودی و ثبت بدهی بیمار' },
    { label: 'گزارش مالی', value: 'نمای تحلیلی', note: 'روزانه، ماهانه و سالانه' },
  ];

  const actions = [
    { to: '/patients/new', title: 'ثبت بیمار', text: 'پرونده جدید را با اطلاعات پایه و درمانی شروع کنید.' },
    { to: '/inventory-add-stock', title: 'خرید دارو', text: 'موجودی انبار را با ثبت هزینه و پرداخت اولیه افزایش دهید.' },
    { to: '/prescriptions/new', title: 'ثبت نسخه و تحویل', text: 'نسخه را بسازید و هم‌زمان دارو را از انبار تحویل دهید.' },
  ];

  return (
    <div className="page">
      <div className="hero-grid">
        <section className="surface hero-card">
          <h2>پیشخوان کلینیک</h2>
          <p>
            این پنل برای کار روزانه طراحی شده است: از پذیرش بیمار تا تحویل دارو،
            تسویه بدهی و رصد جریان مالی.
          </p>
        </section>

        <section className="surface panel">
          <h3>شروع سریع</h3>
          <p className="muted">
            از مسیرهای پرکاربرد پایین برای شروع عملیات روزانه استفاده کنید.
          </p>
          <div className="button-row">
            <Link className="primary-button" to="/patients">
              لیست بیماران
            </Link>
            <Link className="secondary-button" to="/prescriptions/new">
              نسخه جدید
            </Link>
          </div>
        </section>
      </div>

      <div className="stat-grid">
        {stats.map((item) => (
          <section className="surface stat-card" key={item.label}>
            <strong>{item.label}</strong>
            <span>{item.value}</span>
            <p className="muted">{item.note}</p>
          </section>
        ))}
      </div>

      <div className="action-grid">
        {actions.map((action) => (
          <Link className="surface action-card" key={action.to} to={action.to}>
            <h3>{action.title}</h3>
            <p>{action.text}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
