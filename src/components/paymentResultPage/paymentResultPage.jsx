import { money } from '../../utils/helpers/money';
import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { CheckCircle, Clock } from 'react-feather';
import { getOrderDetail } from '../../api/order';
import { CheckoutError } from '../checkout/CheckoutSummary';
function PaymentResultPageContent({id}) {
    const validId = !!id && /^[0-9]+$/.test(id);
    const [order, setOrder] = useState(null);
    const [error, setError] = useState(validId ? '' : 'شماره سفارش مشخص نشده است.');
    const [loading, setLoading] = useState(validId);
    const [attempt, setAttempt] = useState(0);
    useEffect(() => {
        let active = true;
        if (!validId) return;
        getOrderDetail(id).then(response => {if (active) {setOrder(response.data); setError('');}})
            .catch(err => {if (active) setError(err.message);}).finally(() => {if (active) setLoading(false);});
        return () => {active = false;};
    }, [id, validId, attempt]);
    const paid = order && ['paid', 'processing', 'shipped', 'delivered'].includes(order.status);
    return <div dir="rtl" className="max-w-xl mx-auto my-12 px-4"><div className="rounded-2xl bg-white dark:bg-[#111] dark:text-white border dark:border-gray-800 p-8 text-center space-y-5">
        <CheckoutError message={error} onRetry={() => setAttempt(x => x + 1)}/>
        {loading ? <p role="status">در حال بررسی نتیجه از سرور…</p> : order && <>{paid ? <CheckCircle size={56} className="mx-auto text-green-600"/> : <Clock size={56} className="mx-auto text-amber-600"/>}<h1 className="text-2xl font-bold">{paid ? 'پرداخت سفارش تأیید شد' : order.status === 'pending' ? 'پرداخت سفارش تکمیل نشده است' : order.status_label}</h1><p>شماره سفارش: {order.id}</p><p>مبلغ: {money(order.total_price)} تومان</p>{order.status === 'pending' && <Link className="block bg-[#002874] text-white py-3 rounded-xl" to={`/payment?order=${id}`}>تلاش دوباره برای پرداخت</Link>}</>}
        <Link className="block text-blue-700" to="/user/orders">سفارش‌های من</Link><Link className="block text-blue-700" to="/">بازگشت به فروشگاه</Link>
    </div></div>;
}

export default function PaymentResultPage() {
    const [params] = useSearchParams();
    const id = params.get('order');
    return <PaymentResultPageContent key={id || 'missing'} id={id}/>;
}
