import { useQuery } from '@tanstack/react-query';
import { getAllProducts } from './productsApi';
import { getImageUrl } from '../utils/helpers/imageUrl';
export function normalizeCatalogProduct(product) {
    const price = Number(product.price);
    const oldPrice = Number(product.old_price || 0);
    return {...product, _fromApi: true, price: String(price), oldPrice: oldPrice > price ? String(oldPrice) : null,
        image: getImageUrl(product.images?.find(image => image.is_primary)?.image || product.images?.[0]?.image),
        categoryId: product.category, brandId: product.brand, brand: product.brand_name || '',
        shortDescription: product.short_description || '', category: product.category_name || '',
        discount: oldPrice > price ? Math.round((oldPrice - price) / oldPrice * 100) : 0,
        isAmazing: oldPrice > price, isNew: true, colors: [], tags: [], rating: 0, visits: 0};
}
export async function fetchCatalogProducts() {
    const response = await getAllProducts({page_size: 48});
    return (response.data || []).map(normalizeCatalogProduct);
}
export function useCatalogProducts() {
    return useQuery({queryKey: ['storefront-products'], queryFn: fetchCatalogProducts, staleTime: 60000});
}
