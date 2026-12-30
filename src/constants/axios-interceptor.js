import axios from "axios";
import { getAccessToken, getRefreshToken, setTokens, clearTokens } from "../utils/helpers/tokenStorage";

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";
const axiosInstance = axios.create({ baseURL, timeout: 15000 });
let refreshPromise;
axiosInstance.interceptors.request.use(config => {
    const token = getAccessToken();
    if (token) config.headers.Authorization = `Bearer ${token}`;
    if (config.data instanceof FormData) config.headers.delete('Content-Type');
    return config;
});
const messages = value => {
    if (typeof value === 'string') return [value];
    if (Array.isArray(value)) return value.flatMap(messages);
    if (value && typeof value === 'object') return Object.values(value).flatMap(messages);
    return [];
};
axiosInstance.interceptors.response.use(response => response, async error => {
    const config = error.config;
    if (error.response?.status === 401 && config && !config._retry && getRefreshToken()) {
        config._retry = true;
        try {
            if (!refreshPromise) {
                refreshPromise = axios.post(`${baseURL.replace(/\/$/, '')}/accounts/token/refresh/`, {
                    refresh: getRefreshToken(),
                }, { timeout: 15000 }).then(({ data }) => {
                    setTokens(data);
                    return data.access;
                }).finally(() => { refreshPromise = null; });
            }
            const access = await refreshPromise;
            config.headers.Authorization = `Bearer ${access}`;
            return axiosInstance(config);
        } catch (refreshError) {
            if ([400, 401].includes(refreshError.response?.status)) {
                clearTokens();
                window.dispatchEvent(new Event('storage'));
            }
            return Promise.reject(refreshError);
        }
    }
    error.message = messages(error.response?.data?.message || error.response?.data).join(' — ')
        || (error.response ? 'درخواست ناموفق بود. دوباره تلاش کنید.' : 'ارتباط با سرور برقرار نشد.');
    return Promise.reject(error);
});
export default axiosInstance;
