import axiosInstance from "../constants/axios-interceptor";

// دریافت سبد خرید کاربر واردشده
export const getCart = async () => {
    const response = await axiosInstance.get("/cart/");
    return response.data;
};

// افزودن محصول به سبد خرید
export const addToCart = async (productId, quantity = 1) => {
    const response = await axiosInstance.post("/cart/add/", {
        product_id: productId,
        quantity,
    });

    return response.data;
};

// تغییر تعداد محصول در سبد خرید
export const updateCartItem = async (itemId, quantity) => {
    const response = await axiosInstance.patch(`/cart/items/${itemId}/`, {
        quantity,
    });

    return response.data;
};

// حذف یک محصول از سبد خرید
export const removeCartItem = async (itemId) => {
    const response = await axiosInstance.delete(
        `/cart/items/${itemId}/delete/`
    );

    return response.data;
};

// خالی کردن کل سبد خرید
export const clearCart = async () => {
    const response = await axiosInstance.delete("/cart/clear/");
    return response.data;
};