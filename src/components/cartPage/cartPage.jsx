import { useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { useCart } from '../../store/cart';
import CartEmpty from './cartEmpty';
import CartItemsList from './cartItemsList';
import ShippingProgress from '../shippingPage/shippingProgress';
import CheckoutSummary, { CheckoutError } from '../checkout/CheckoutSummary';
import { getImageUrl } from '../../utils/helpers/imageUrl';

export default function CartPage() {
    const {cart, loading, pending, error, refresh, update, remove, clear} = useCart();
    const navigate = useNavigate();
    useEffect(() => {refresh().catch(() => {});}, [refresh]);
    const mutate = async action => {try {await action();} catch (err) {toast.error(err.message); await refresh().catch(() => {});}};
    const items = (cart?.items || []).map(item => ({...item, name: item.product_name, price: Number(item.product_price), image: getImageUrl(item.product_image)}));
    const unavailable = items.some(item => !item.is_active || item.quantity > item.stock);
    return <div dir="rtl" className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a] px-4 py-6"><div className="max-w-6xl mx-auto">
        <ShippingProgress currentStep={1}/><h1 className="text-2xl font-bold mb-5 dark:text-white">سبد خرید</h1>
        <CheckoutError message={error} onRetry={() => refresh().catch(() => {})}/>
        {loading && !cart ? <p role="status">در حال دریافت سبد خرید…</p> : cart && !items.length ? <CartEmpty/> : cart && <div className="grid lg:grid-cols-[1fr_340px] gap-6 items-start">
            <div>{unavailable && <CheckoutError message="موجودی بعضی کالاها تغییر کرده است. تعداد را اصلاح کنید یا کالا را حذف کنید."/>}
                <CartItemsList items={items} busy={pending > 0 || loading} onUpdateQuantity={(id, qty) => mutate(() => update(id, qty))} onRemove={id => mutate(() => remove(id))}/>
                <div className="flex justify-between mt-4"><Link className="text-blue-700" to="/products">ادامه خرید</Link><button disabled={pending > 0 || loading} className="text-red-600 disabled:opacity-50" onClick={() => mutate(clear)}>خالی کردن سبد</button></div>
            </div>
            <CheckoutSummary subtotal={cart.total_price} total={cart.total_price}>
                <p className="text-xs text-gray-500">مبلغ نهایی با قیمت و موجودی روز هنگام ثبت سفارش بررسی می‌شود. هزینه ارسال در حال حاضر صفر است.</p>
                <button className="w-full bg-[#002874] text-white rounded-xl py-3 disabled:opacity-50" disabled={pending > 0 || loading || unavailable} onClick={() => navigate('/shipping')}>ادامه و انتخاب آدرس</button>
            </CheckoutSummary>
        </div>}
    </div></div>;
}
