import { Link } from 'react-router-dom';
import { money } from '../../utils/helpers/money';
export function CheckoutError({message, onRetry}) {
    if (!message) return null;
    return <div role="alert" className="p-4 rounded-xl bg-red-50 text-red-700 mb-4"><p>{message}</p>{onRetry && <button onClick={onRetry} className="underline mt-2">تلاش دوباره</button>}</div>;
}
export default function CheckoutSummary({subtotal, discount = 0, shipping = 0, total, children}) {
    return <aside className="bg-white dark:bg-[#111] dark:text-white border border-gray-200 dark:border-gray-800 rounded-2xl p-5 space-y-4 lg:sticky lg:top-24">
        <h2 className="font-bold">خلاصه سفارش</h2>
        <dl className="space-y-3 text-sm">{[['جمع کالاها', subtotal], ['تخفیف', discount], ['هزینه ارسال', shipping], ['مبلغ قابل پرداخت', total ?? subtotal]].map(([label, amount]) => <div className="flex justify-between gap-3" key={label}><dt>{label}</dt><dd>{money(amount)} تومان</dd></div>)}</dl>
        {children}
    </aside>;
}
export function OrderItems({items = []}) {
    return <div className="space-y-3">{items.map(item => <div key={item.id} className="border-b py-3 text-sm"><Link className="text-blue-700" to={`/product/${item.product_id ?? item.product}`}>{item.product_name}</Link><div className="flex justify-between mt-2"><span>{item.quantity} عدد</span><span>{money(item.total_price)} تومان</span></div></div>)}</div>;
}
