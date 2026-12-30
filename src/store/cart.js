import { create } from 'zustand';
import { getCart, addToCart, updateCartItem, removeCartItem, clearCart } from '../api/cartAPI';
import { getAccessToken, getRefreshToken } from '../utils/helpers/tokenStorage';

let queue = Promise.resolve();
let version = 0;
let session = 0;
export const useCart = create((set, get) => ({
    cart: null, loading: false, pending: 0, error: '',
    reset: () => { session++; version++; set({cart: null, loading: false, error: ''}); },
    refresh: async () => {
        if (!getAccessToken() && !getRefreshToken()) { get().reset(); return; }
        const current = ++version;
        set({loading: true, error: ''});
        try {
            const response = await getCart();
            if (current === version) set({cart: response.data});
            return response.data;
        } catch (error) {
            if (current === version) set({error: error.message});
            throw error;
        } finally { if (current === version) set({loading: false}); }
    },
    mutate: (action, ...args) => {
        set(state => ({pending: state.pending + 1, error: ''}));
        const current = ++version;
        const owner = session;
        const run = queue.catch(() => {}).then(async () => {
            // Logout invalidates queued mutations as well as in-flight responses.
            if (owner !== session || (!getAccessToken() && !getRefreshToken())) throw new Error('برای خرید وارد حساب کاربری شوید.');
            const response = await action(...args);
            if (owner === session && (getAccessToken() || getRefreshToken())) set({cart: response.data});
            return response.data;
        }).catch(error => { if (current === version) set({error: error.message}); throw error; })
          .finally(() => set(state => ({pending: Math.max(0, state.pending - 1), loading: false})));
        queue = run;
        return run;
    },
    add: (id, quantity = 1) => get().mutate(addToCart, id, quantity),
    update: (id, quantity) => get().mutate(updateCartItem, id, quantity),
    remove: id => get().mutate(removeCartItem, id),
    clear: () => get().mutate(clearCart),
}));
