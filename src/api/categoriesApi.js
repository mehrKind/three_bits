
import axiosInstance from "../constants/axios-interceptor";

export const getCategories = async (params = {}) => {
    const response = await axiosInstance.get("/catalog/categories/", {
        params,
    });

    return response.data;
};

export const getCategoryById = async (id) => {
    const response = await axiosInstance.get(`/catalog/categories/${id}/`);

    return response.data;
};

export const getCategoryAttributes = async (categoryId) => {
    const response = await axiosInstance.get(
        `/catalog/categories/${categoryId}/attributes/`
    );

    return response.data;
};