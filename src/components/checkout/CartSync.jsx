import { useQueryClient } from '@tanstack/react-query';
import client from '../../constants/axios-interceptor';
import { useEffect } from 'react';
import { useCart } from '../../store/cart';
export default function CartSync() {
    const queryClient = useQueryClient();
    useEffect(() => {
        let active = true, running = false, previous;
        async function check() {
            if (running) return;
            running = true;
            try {
                const { data } = await client.get('/catalog/revision/');
                if (!active || !data.revision || previous === data.revision) return;
                previous = data.revision;
                queryClient.invalidateQueries({queryKey: ['storefront-products']});
                for (const key of ['filtered-products', 'brand', 'filter-brands', 'filter-categories']) queryClient.invalidateQueries({queryKey: [key]});
                window.dispatchEvent(new Event('catalog-updated'));
                const cart = useCart.getState();
                if (!cart.loading && !cart.pending && cart.cart?.items?.length) await cart.refresh();
            } catch { previous = undefined; }
            finally { running = false; }
        }
        check();
        const timer = setInterval(check, 8000);
        window.addEventListener('focus', check);
        window.addEventListener('online', check);
        return () => {
            active = false;
            clearInterval(timer);
            window.removeEventListener('focus', check);
            window.removeEventListener('online', check);
        };
    }, [queryClient]);
    useEffect(() => {
        const sync = event => {
            if (event?.key && !['access_token', 'refresh_token'].includes(event.key)) return; useCart.getState().reset(); useCart.getState().refresh().catch(() => {}); };
        sync();
        window.addEventListener('storage', sync);
        window.addEventListener('cart-changed', sync);
        return () => {window.removeEventListener('storage', sync); window.removeEventListener('cart-changed', sync);};
    }, []);
    return null;
}
