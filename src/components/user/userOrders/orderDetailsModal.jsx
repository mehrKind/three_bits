import { X } from 'react-feather';
import { Link } from 'react-router-dom';
const money = value => Number(value || 0).toLocaleString('fa-IR');
const OrderDetailsModal = ({isOpen, order, onClose}) => {
    if (!isOpen || !order) return null;
    return <div className="fixed inset-0 z-[100] bg-black/50 flex items-center justify-center p-4" onClick={onClose}>
        <section role="dialog" aria-modal="true" aria-label={`جزئیات سفارش ${order.id}`} className="bg-white dark:bg-[#111] dark:text-white rounded-2xl p-5 w-full max-w-2xl max-h-[90vh] overflow-auto" onClick={event => event.stopPropagation()}>
            <header className="flex justify-between items-center border-b pb-4"><h2 className="font-bold">سفارش #{order.id}</h2><button aria-label="بستن جزئیات" onClick={onClose}><X size={20}/></button></header>
            <p className="mt-4">{order.status_label} — {new Date(order.created_at).toLocaleDateString('fa-IR')}</p>
            <div className="my-4 p-4 bg-gray-50 dark:bg-gray-900 rounded-xl space-y-2">
                <h3 className="font-bold">آدرس تحویل</h3><p>{order.receiver_name} — {order.receiver_phone}</p>
                <p>{[order.province, order.city, order.address_text].filter(Boolean).join('، ')}</p>
                <p>کد پستی: {order.postal_code || 'ثبت نشده'}</p>
            </div>
            <h3 className="font-bold mb-3">اقلام سفارش</h3>
            {(order.items || []).map(item => <div key={item.id} className="flex justify-between gap-3 border-b py-3 text-sm"><div><Link className="text-blue-700" to={`/product/${item.product_id}`}>{item.product_name}</Link><p>{item.product_model} — {item.quantity} عدد × {money(item.price)} تومان</p></div><span>{money(item.total_price)} تومان</span></div>)}
            <dl className="mt-4 space-y-2 text-sm">{[['جمع کالاها', order.subtotal], ['تخفیف', order.discount], ['هزینه ارسال', order.shipping_cost], ['مبلغ نهایی', order.total_price]].map(([label, amount]) => <div className="flex justify-between" key={label}><dt>{label}</dt><dd>{money(amount)} تومان</dd></div>)}</dl>
        </section>
    </div>;
};
export default OrderDetailsModal;
