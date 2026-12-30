import { toast } from 'react-toastify';
import { useCart } from '../../store/cart';
import { getAccessToken, getRefreshToken } from './tokenStorage';
import { getProductById } from '../../api/productsApi';

const adding = new Set();
export async function addProductToCart(product, quantity = 1) {
    if (!getAccessToken() && !getRefreshToken()) {
        window.location.assign(`/login?redirect=${encodeURIComponent(window.location.pathname + window.location.search)}`);
        return false;
    }
    if (!product?.id || adding.has(product.id)) return false;
    adding.add(product.id);
    try {
        // Older promotional cards must never add a different live product sharing a sample ID.
        if (!product.sku && !product._fromApi) {
            const response = await getProductById(product.id);
            if (response.data.name !== product.name) {
                toast.info('برای انتخاب محصول، مشخصات کالا را بررسی کنید.');
                window.location.assign(`/product/${product.id}`);
                return false;
            }
        }
        await useCart.getState().add(product.id, quantity);
        toast.success('محصول به سبد خرید اضافه شد.');
        return true;
    } catch (error) { await useCart.getState().refresh().catch(() => {}); toast.error(error.message); return false; }
    finally { adding.delete(product.id); }
}
