import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { useCart } from '../../store/cart';
import { getMyAddresses, createAddress } from '../../api/address';
import { createOrder } from '../../api/order';
import { checkoutRequest, clearCheckoutRequest } from '../../utils/helpers/checkoutRequest';
import AddressFormModal from '../user/userAddresses/addressFormModal';
import ShippingSavedAddresses from './shippingSavedAddresses';
import ShippingProgress from './shippingProgress';
import CheckoutSummary, { CheckoutError, OrderItems } from '../checkout/CheckoutSummary';

export default function ShippingPage() {
    const {cart, refresh, pending} = useCart();
    const [addresses, setAddresses] = useState([]);
    const [selectedId, setSelectedId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [attempt, setAttempt] = useState(0);
    const [modal, setModal] = useState(false);
    const [savingAddress, setSavingAddress] = useState(false);
    const [submitting, setSubmitting] = useState(false);
    const submittingRef = useRef(false);
    const navigate = useNavigate();
    useEffect(() => {
        let active = true;
        Promise.all([refresh(), getMyAddresses()]).then(([, list]) => {
            if (active) {setAddresses(list); setSelectedId(id => list.some(a => a.id === id) ? id : (list.find(a => a.isDefault)?.id ?? list[0]?.id ?? null)); setError('');}
        }).catch(err => {if (active) setError(err.message);}).finally(() => {if (active) setLoading(false);});
        return () => {active = false;};
    }, [refresh, attempt]);
    const addAddress = async data => {
        setSavingAddress(true);
        try {
            const address = await createAddress(data);
            const list = await getMyAddresses();
            setAddresses(list); setSelectedId(address.id); setModal(false);
            toast.success('آدرس ثبت شد.');
        } catch (err) {toast.error(err.message);}
        finally {setSavingAddress(false);}
    };
    const submit = async () => {
        if (!selectedId || !cart?.items?.length || submittingRef.current) return;
        submittingRef.current = true; setSubmitting(true); setError('');
        try {
            const response = await createOrder(selectedId, {requestId: checkoutRequest(selectedId, cart.signature), signature: cart.signature});
            clearCheckoutRequest();
            useCart.getState().reset();
            window.dispatchEvent(new Event('cart-changed'));
            navigate(`/payment?order=${response.data.id}`, {replace: true});
        } catch (err) {
            setError(err.message);
            // Keep the displayed cart after a timeout: retrying uses the same request ID.
            if ([400, 404, 409].includes(err.response?.status)) {
                clearCheckoutRequest();
                await refresh().catch(() => {});
                const list = await getMyAddresses().catch(() => null);
                if (list) {setAddresses(list); if (!list.some(a => a.id === selectedId)) setSelectedId(null);}
            }
        } finally {submittingRef.current = false; setSubmitting(false);}
    };
    const unavailable = cart?.items?.some(item => !item.is_active || item.quantity > item.stock);
    return <div dir="rtl" className="bg-gray-50 dark:bg-[#0a0a0a] min-h-screen px-4 py-6"><div className="max-w-6xl mx-auto">
        <ShippingProgress currentStep={2}/><h1 className="text-2xl font-bold mb-5 dark:text-white">انتخاب آدرس و ثبت سفارش</h1>
        <CheckoutError message={error} onRetry={() => {setLoading(true); setAttempt(x => x + 1);}}/>
        {loading ? <p role="status">در حال دریافت اطلاعات…</p> : !cart?.items?.length ? <Link to="/cart" className="text-blue-700">سبد خرید خالی است؛ بازگشت به سبد</Link> : <div className="grid lg:grid-cols-[1fr_340px] gap-6 items-start">
            <div className="space-y-4"><ShippingSavedAddresses addresses={addresses} selectedId={selectedId} onSelect={address => setSelectedId(address.id)} onAddNew={() => setModal(true)}/>
                {!addresses.length && <p className="dark:text-white">برای ادامه، یک آدرس ثبت کنید.</p>}
                <div className="bg-white dark:bg-[#111] rounded-2xl p-5 dark:text-white"><h2 className="font-bold">کالاهای سفارش</h2><OrderItems items={cart.items}/></div>
                <Link to="/cart" className="block text-blue-700">ویرایش سبد خرید</Link>
            </div>
            <CheckoutSummary subtotal={cart.total_price} total={cart.total_price}>
                <p className="text-xs text-gray-500">پس از ثبت، کالاها ۱۵ دقیقه برای پرداخت رزرو می‌شوند. هزینه ارسال فعلاً صفر است.</p>
                {unavailable && <CheckoutError message="موجودی تغییر کرده است. ابتدا سبد را ویرایش کنید."/>}
                <button disabled={!selectedId || submitting || pending > 0 || unavailable} onClick={submit} className="w-full py-3 rounded-xl bg-[#002874] text-white disabled:opacity-50">{submitting ? 'در حال ثبت…' : 'ثبت سفارش و ادامه پرداخت'}</button>
            </CheckoutSummary>
        </div>}
        <AddressFormModal key={modal ? 'open' : 'closed'} isOpen={modal} address={null} onClose={() => {if (!savingAddress) setModal(false);}} onSave={addAddress} isSaving={savingAddress}/>
    </div></div>;
}
