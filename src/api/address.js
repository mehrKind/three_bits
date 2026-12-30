// src/services/addresses.js

import axiosInstance from "../constants/axios-interceptor";
import { getAccessToken } from "../utils/helpers/tokenStorage";

const getConfig = () => ({
    headers: {
        Authorization: `Bearer ${getAccessToken()}`,
    },
});

// تبدیل نام فیلدهای بک‌اند به فرانت‌اند
const normalizeAddress = (address) => ({
    ...address,
    receiverName: address.receiver_name ?? address.receiverName ?? "",
    postalCode: address.postal_code ?? address.postalCode ?? "",
    isDefault: address.is_default ?? address.isDefault ?? false,
});

// تبدیل نام فیلدهای فرانت‌اند به بک‌اند
const serializeAddress = (data) => ({
    title: data.title,
    receiver_name: data.receiverName,
    phone: data.phone,
    province: data.province,
    city: data.city,
    address: data.address,
    postal_code: data.postalCode || "",
    is_default: Boolean(data.isDefault),
});

// دریافت همه آدرس‌های کاربر
export const getMyAddresses = async () => {
    const response = await axiosInstance.get("addresses/", getConfig());

    const addresses = response.data?.data ?? response.data;

    return Array.isArray(addresses)
        ? addresses.map(normalizeAddress)
        : [];
};

// افزودن آدرس جدید
export const createAddress = async (data) => {
    const response = await axiosInstance.post(
        "addresses/",
        serializeAddress(data),
        getConfig()
    );

    const address = response.data?.data ?? response.data;

    return normalizeAddress(address);
};

// ویرایش آدرس
export const updateAddress = async (id, data) => {
    const response = await axiosInstance.patch(
        `addresses/${id}/`,
        serializeAddress(data),
        getConfig()
    );

    const address = response.data?.data ?? response.data;

    return normalizeAddress(address);
};

// حذف آدرس
export const deleteAddress = async (id) => {
    return axiosInstance.delete(`addresses/${id}/`, getConfig());
};

// انتخاب آدرس پیش‌فرض
export const setDefaultAddress = async (id) => {
    const response = await axiosInstance.patch(
        `addresses/${id}/set-default/`,
        null,
        getConfig()
    );

    return response.data;
};