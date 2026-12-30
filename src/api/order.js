
import axiosInstance from "../constants/axios-interceptor";
import { getAccessToken } from "../utils/helpers/tokenStorage";

// دریافت سفارش‌های کاربر واردشده
export const getMyOrders = async () => {
    const response = await axiosInstance.get("/orders/", {
            headers: {
            Authorization: `Bearer ${getAccessToken()}`,
        },
    });
    return response.data;
};

// ثبت سفارش از سبد خرید
export const createOrder = async (addressId, {requestId, signature} = {}) => {
    const response = await axiosInstance.post("/orders/", {
        address_id: addressId,
        request_id: requestId,
        cart_signature: signature,
    });

    return response.data;
};

// دریافت جزئیات یک سفارش
export const getOrderDetail = async (orderId) => {
    const response = await axiosInstance.get(`/orders/${orderId}/`);
    return response.data;
};

// لغو سفارش
export const cancelOrder = async (orderId) => {
    const response = await axiosInstance.patch(
        `/orders/${orderId}/cancel/`
    );

    return response.data;
};

// پرداخت سفارش با کیف پول
export const payOrderWithWallet = async (orderId) => {
    const response = await axiosInstance.post(
        `/orders/${orderId}/pay-wallet/`
    );

    return response.data;
};
