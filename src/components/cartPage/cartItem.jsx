import { Link } from 'react-router-dom';
import { Plus, Minus, Trash2, ShoppingBag } from 'react-feather';
import { money } from '../../utils/helpers/money';
export default function CartItem({item, busy, onUpdateQuantity, onRemove}) {
    return <article className="flex gap-4 p-4 dark:text-white">
        <Link to={`/product/${item.product}`} className="w-20 h-20 shrink-0 bg-gray-50 rounded-xl p-2">{item.image ? <img src={item.image} alt={item.name} className="w-full h-full object-contain"/> : <ShoppingBag className="w-full h-full text-gray-300"/>}</Link>
        <div className="flex-1 min-w-0"><div className="flex justify-between gap-3"><Link to={`/product/${item.product}`} className="text-sm font-bold">{item.name}</Link><button aria-label={`حذف ${item.name}`} disabled={busy} onClick={() => onRemove(item.id)}><Trash2 size={18}/></button></div>
            <p className="text-xs text-gray-500 my-2">قیمت واحد: {money(item.price)} تومان</p>
            {(!item.is_active || item.quantity > item.stock) && <p className="text-red-600 text-xs mb-2">{item.is_active ? `موجودی فعلی: ${item.stock}` : 'این کالا غیرفعال شده است.'}</p>}
            <div className="flex flex-wrap justify-between items-center gap-3"><div className="flex items-center gap-3 bg-gray-100 dark:bg-gray-800 rounded-lg p-2"><button aria-label={`افزایش تعداد ${item.name}`} disabled={busy || !item.is_active || item.quantity >= item.stock} onClick={() => onUpdateQuantity(item.id, item.quantity + 1)} className="disabled:opacity-30"><Plus size={16}/></button><span>{item.quantity.toLocaleString('fa-IR')}</span><button aria-label={`کاهش تعداد ${item.name}`} disabled={busy || item.quantity <= 1 || !item.is_active} onClick={() => onUpdateQuantity(item.id, Math.min(item.quantity - 1, item.stock || 1))} className="disabled:opacity-30"><Minus size={16}/></button></div><strong>{money(item.total_price)} تومان</strong></div>
        </div>
    </article>;
}
