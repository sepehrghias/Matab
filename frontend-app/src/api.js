import axios from 'axios';

const baseURL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

const api = axios.create({
    baseURL,
});

// این بخش توکن را از مرورگر می‌خواند و به هدر درخواست‌ها اضافه می‌کند
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            // دقت کنید که در DRF پیش‌فرض کلمه Token استفاده می‌شود
            config.headers.Authorization = `Token ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

export default api;
