import axiosInstance from "../constants/axios-interceptor";
import { getAccessToken } from "../utils/helpers/tokenStorage";

const getConfig = () => ({
    headers: {
        Authorization: `Bearer ${getAccessToken()}`,
    },
});

// دریافت موجودی کیف پول
export const getMyWallet = async () => {
    const response = await axiosInstance.get('wallet/', getConfig());
    return response.data.data;
};

// تاریخچه تراکنش‌ها
export const getWalletTransactions = async () => {
    const response = await axiosInstance.get('wallet/transactions/', getConfig());
    return response.data.data;
};

// شارژ تستی
export const topUpWallet = async (amount) => {
    const response = await axiosInstance.post(
        'wallet/top-up/',
        { amount },
        getConfig()
    );
    return response.data.data;
};