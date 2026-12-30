
import axiosInstance from "../constants/axios-interceptor";

export const getProducts = async (params = {}) => {
    const response = await axiosInstance.get("/catalog/products/", {
        params,
    });

    return response.data;
};

export const getProductById = async (id) => {
    const response = await axiosInstance.get(`/catalog/products/${id}/`);

    return response.data;
};
export async function getAllProducts(params = {}) {
    const first = await getProducts({...params, page: 1, page_size: 48});
    const products = new Map(first.data.map(p => [p.id, p]));
    for (let page = 2; page <= first.pagination.total_pages; page++) {
        const next = await getProducts({...params, page, page_size: 48});
        next.data.forEach(p => products.set(p.id, p));
    }
    return {...first, data: [...products.values()]};
}
