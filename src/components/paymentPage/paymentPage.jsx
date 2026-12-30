import { money } from '../../utils/helpers/money';
import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { getOrderDetail, payOrderWithWallet } from '../../api/order';
import { getMyWallet } from '../../api/wallet';
import ShippingProgress from '../shippingPage/shippingProgress';
import CheckoutSummary, {CheckoutError, OrderItems} from '../checkout/CheckoutSummary';

function PaymentPageContent({id}) {
    const validId = !!id && /^[0-9]+$/.test(id);
    const [order, setOrder] = useState(null);
    const [wallet, setWallet] = useState(null);
    const [loading, setLoading] = useState(validId);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState(validId ? '' : 'شماره سفارش مشخص نشده است.');
    const [walletError, setWalletError] = useState('');
    const [now, setNow] = useState(Date.now);
    const [attempt, setAttempt] = useState(0);
    const inFlight = useRef(false);
    const navigate = useNavigate();
    useEffect(() => {
        let active = true;
        if (!validId) return;
        getOrderDetail(id).then(response => {if (active) {setOrder(response.data); setError('');}})
            .catch(err => {if (active) setError(err.message);}).finally(() => {if (active) setLoading(false);});
        getMyWallet().then(data => {if (active) {setWallet(data); setWalletError('');}}).catch(err => {if (active) setWalletError(err.message);});
        return () => {active = false;};
    }, [id, validId, attempt]);
    useEffect(() => {const timer = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(timer);}, []);
    const remaining = order?.expires_at ? Math.max(0, Math.ceil((new Date(order.expires_at).getTime() - now) / 1000)) : null;
    const payable = order?.status === 'pending' && (remaining === null || remaining > 0);
    const run = async action => {
        if (inFlight.current || !payable) return;
        inFlight.current = true; setBusy(true); setError('');
        try {await action();}
        catch (err) {
            setError(err.message);
            // A lost response is resolved by reading the persisted order before retrying.
            await getOrderDetail(id).then(response => {
                setOrder(response.data);
                if (['paid', 'processing', 'shipped', 'delivered'].includes(response.data.status)) navigate(`/payment/result?order=${id}`, {replace: true});
            }).catch(() => {});
        } finally {inFlight.current = false; setBusy(false);}
    };
    const pay = () => run(async () => {
        await payOrderWithWallet(id);
        navigate('/payment/result?order=' + id, {replace: true});
    });
    const paid = order && ['paid', 'processing', 'shipped', 'delivered'].includes(order.status);
    return <div dir="rtl" className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a] px-4 py-6"><div className="max-w-6xl mx-auto">
        <ShippingProgress currentStep={3}/><h1 className="text-2xl font-bold mb-5 dark:text-white">پرداخت سفارش {order ? `#${order.id}` : ''}</h1>
        <CheckoutError message={error} onRetry={() => setAttempt(x => x + 1)}/>
        {loading ? <p role="status">در حال دریافت سفارش…</p> : order ? <div className="grid lg:grid-cols-[1fr_340px] gap-6 items-start">
            <div className="space-y-4"><section className="bg-white dark:bg-[#111] dark:text-white p-5 rounded-2xl border dark:border-gray-800"><h2 className="font-bold mb-3">آدرس تحویل</h2><p>{order.receiver_name} — {order.receiver_phone}</p><p className="mt-2 text-sm">{[order.province, order.city, order.address_text].join('، ')}</p><p className="mt-2 text-sm">کد پستی: {order.postal_code || 'ثبت نشده'}</p><OrderItems items={order.items}/></section>
                {payable && <section className="bg-white dark:bg-[#111] dark:text-white p-5 rounded-2xl border dark:border-gray-800 space-y-4"><h2 className="font-bold">روش پرداخت</h2>
                    <label className="flex items-center gap-2"><input type="radio" name="payment" checked readOnly/>کیف پول — موجودی: {wallet ? `${money(wallet.balance)} تومان` : 'دریافت نشده'}</label>
                    <CheckoutError message={walletError}/>
                </section>}
            </div>
            <CheckoutSummary subtotal={order.subtotal} discount={order.discount} shipping={order.shipping_cost} total={order.total_price}>
                {payable ? <><p className="text-sm text-gray-500">{remaining === null ? 'در انتظار پرداخت' : `مهلت پرداخت: ${Math.floor(remaining / 60)}:${String(remaining % 60).padStart(2, '0')}`}</p>
                    {<button disabled={busy || ((!wallet || Number(wallet.balance) < Number(order.total_price)))} onClick={pay} className="w-full rounded-xl bg-[#002874] text-white py-3 disabled:opacity-50">{busy ? 'در حال پردازش…' : 'پرداخت از کیف پول'}</button>}
                    {wallet && Number(wallet.balance) < Number(order.total_price) && <p className="text-red-600 text-sm">موجودی کیف پول کافی نیست.</p>}</> : <p className="font-bold">{paid ? 'این سفارش پرداخت شده است.' : order.status === 'pending' ? 'مهلت پرداخت به پایان رسیده است.' : order.status_label}</p>}
                {paid && <Link className="block text-blue-700" to={`/payment/result?order=${id}`}>مشاهده نتیجه پرداخت</Link>}
                <Link className="block text-blue-700" to="/user/orders">سفارش‌های من</Link>
            </CheckoutSummary>
        </div> : <Link className="text-blue-700" to="/user/orders">انتخاب سفارش از پنل کاربری</Link>}
    </div></div>;
}

export default function PaymentPage() {
    const [params] = useSearchParams();
    const id = params.get('order');
    return <PaymentPageContent key={id || 'missing'} id={id}/>;
}