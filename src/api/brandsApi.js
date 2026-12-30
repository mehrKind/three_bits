
import axiosInstance from "../constants/axios-interceptor";

export const getBrands = async (params = {}) => {
    const response = await axiosInstance.get("/catalog/brands/", {
        params,
    });

    return response.data;
};

export const getBrandById = async (id) => {
    const response = await axiosInstance.get(`/catalog/brands/${id}/`);

    return response.data;
};