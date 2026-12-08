import axios from "axios";
import { getToken } from "./auth";
import { ElMessage } from "element-plus";
import { logout } from "./auth";
import router from "@/router";

const service = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || '',
    timeout: 30000,
    headers: {
        "Content-Type": "application/json",
    },
},error => Promise.reject(error)
)


service.interceptors.request.use(config => {
    const token = getToken();
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
})


service.interceptors.response.use((response) => {
    const data = response.data;
    if (data.code !== 200) {
        ElMessage.error(data.message || '请求失败');
        if (data.code === 401) {
            logout();
            router.push('/login');
            return Promise.reject(data);
        }
    }
    return data;
}, (error) => {
    if (error.response) {
        const isLoginRequest = error.config?.url?.endsWith('/api/auth/login')
        if (error.response.status === 401 && !isLoginRequest) {
            ElMessage.error('登录已过期，请重新登录');
            logout();
            router.push('/login');
        }else {
            ElMessage.error(error.response.data?.message || '请求失败');
        }
    }else {
        ElMessage.error('网络异常,请求失败');
    }
    return Promise.reject(error);
})

export default service;