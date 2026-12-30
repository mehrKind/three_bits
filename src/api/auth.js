import axiosInstance from "../constants/axios-interceptor";
import { getRefreshToken, setTokens, clearTokens, getAccessToken } from "../utils/helpers/tokenStorage";

// مرحله ۱: ارسال کد
export const sendOtp = async (phone) => {
    const response = await axiosInstance.post("/accounts/send-otp/", { phone });
    return response.data;
};

// مرحله ۲: تایید کد، و در صورت موفقیت ذخیره‌ی توکن‌ها
export const verifyOtp = async (phone, code) => {
    const response = await axiosInstance.post("/accounts/verify-otp/", {
        phone,
        code,
    });

    const { access, refresh } = response.data.data;
    setTokens({ access, refresh });

    return response.data;
};

// مرحله ۳: تکمیل پروفایل (با توکن)
export const completeRegistration = async ({ firstName, lastName, password }) => {
    const response = await axiosInstance.post("/accounts/complete-registration/", {
        first_name: firstName,
        last_name: lastName,
        password,
    });
    return response.data;
};
// اطلاعات کاربر فعلی
export const getMe = async () => {
    const response = await axiosInstance.get("/accounts/me/", {
        headers: {
            Authorization: `Bearer ${getAccessToken()}`,
        },
    });
    return response.data;
};

// ویرایش پروفایل
export const updateMe = async (payload) => {
    const response = await axiosInstance.patch("/accounts/me/", payload, {
        headers: {
            Authorization: `Bearer ${getAccessToken()}`,
        },
    });
    return response.data;
};

// خروج
export const logoutUserAPI = async () => {
    const refresh = getRefreshToken();
    try {
        if (refresh) {
            await axiosInstance.post(
                "/accounts/logout/",
                { refresh },
                {
                    headers: {
                        Authorization: `Bearer ${getAccessToken()}`,
                    },
                }
            );
        }
    } finally {
        clearTokens();
    }
};
export const changePassword = async (payload) => {
    const response = await axiosInstance.post('/accounts/change-password/', payload);
    return response.data;
};
