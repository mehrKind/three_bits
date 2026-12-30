import { useState } from 'react';
import { ChevronDown, Check, RotateCcw } from 'react-feather';
import { normalizePriceInput } from '../../utils/helpers/productFilters';

function FilterSection({title, children, initialOpen = false}) {
    const [open, setOpen] = useState(initialOpen);
    return <section className="p-4"><button type="button" aria-expanded={open} onClick={() => setOpen(value => !value)} className="flex items-center justify-between w-full text-sm font-bold py-2 text-gray-900 dark:text-white">{title}<ChevronDown size={16} className={open ? 'rotate-180' : ''}/></button>{open && <div className="mt-3 space-y-2">{children}</div>}</section>;
}
export default function ProductsFilterSidebar({categories = [], brands = [], tempFilters, onTempFilterChange, onApply, onClearAll, totalResults = 0, loading = false, error = ''}) {
    const toggle = (name, id) => {
        const value = String(id);
        onTempFilterChange({[name]: tempFilters[name].includes(value) ? tempFilters[name].filter(item => item !== value) : [...tempFilters[name], value]});
    };
    return <form onSubmit={event => {event.preventDefault(); onApply();}} className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800">
        <header className="p-4 flex justify-between items-center border-b dark:border-gray-800"><h2 className="font-bold dark:text-white">فیلترها</h2><button type="button" className="text-xs text-red-600 flex items-center gap-1" onClick={onClearAll}><RotateCcw size={14}/>حذف همه</button></header>
        <div className="divide-y divide-gray-100 dark:divide-gray-800">
            {[{key: 'categories', title: 'دسته‌بندی', items: categories}, {key: 'brands', title: 'برند', items: brands}].map(group => <FilterSection key={group.key} title={group.title} initialOpen={group.key === 'categories' || tempFilters[group.key].length > 0}>
                {loading ? <p className="text-xs text-gray-500">در حال دریافت گزینه‌ها…</p> : <div className="max-h-48 overflow-y-auto space-y-1">{group.items.map(item => <label key={item.id} className="flex items-center gap-2 p-2 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 cursor-pointer"><input type="checkbox" checked={tempFilters[group.key].includes(String(item.id))} onChange={() => toggle(group.key, item.id)} className="h-4 w-4 accent-blue-800"/><span className="text-xs text-gray-700 dark:text-gray-300">{item.name}</span></label>)}{!group.items.length && <p className="text-xs text-gray-500">گزینه‌ای ثبت نشده است.</p>}</div>}
            </FilterSection>)}
            <FilterSection title="محدوده قیمت (تومان)" initialOpen={true}>
                <div className="flex gap-2">{[{key: 'minPrice', label: 'از قیمت'}, {key: 'maxPrice', label: 'تا قیمت'}].map(field => <label key={field.key} className="min-w-0 flex-1 text-xs text-gray-500">{field.label}<input aria-label={field.label} inputMode="decimal" dir="ltr" value={tempFilters[field.key]} onChange={event => onTempFilterChange({[field.key]: normalizePriceInput(event.target.value)})} className="w-full mt-1 p-2 rounded-lg border dark:border-gray-700 bg-gray-50 dark:bg-gray-800 dark:text-white"/></label>)}</div>
                <div className="flex flex-wrap gap-1">{[{label: 'زیر ۱ میلیون', minPrice: '', maxPrice: '1000000'}, {label: '۱ تا ۵ میلیون', minPrice: '1000000', maxPrice: '5000000'}, {label: 'بیشتر از ۵ میلیون', minPrice: '5000000', maxPrice: ''}].map(({label, ...range}) => <button type="button" key={label} onClick={() => onTempFilterChange(range)} className="text-[10px] rounded-lg px-2 py-1 bg-gray-100 dark:bg-gray-800 dark:text-gray-300">{label}</button>)}</div>
            </FilterSection>
            <FilterSection title="وضعیت کالا" initialOpen={true}>{[{key: 'onlyAvailable', label: 'فقط کالاهای موجود'}, {key: 'onlyDiscounted', label: 'فقط تخفیف‌دار'}].map(item => <label key={item.key} className="flex items-center gap-2 py-2 text-xs text-gray-700 dark:text-gray-300"><input type="checkbox" checked={tempFilters[item.key]} onChange={event => onTempFilterChange({[item.key]: event.target.checked})} className="h-4 w-4 accent-blue-800"/>{item.label}</label>)}</FilterSection>
        </div>
        <footer className="p-4 border-t dark:border-gray-800">{error && <p role="alert" className="text-xs text-red-600 mb-3">{error}</p>}<button type="submit" className="flex items-center justify-center gap-2 w-full py-3 bg-[#002874] text-white rounded-xl text-sm"><Check size={16}/>اعمال فیلترها</button><p className="mt-2 text-center text-xs text-gray-500">{totalResults.toLocaleString('fa-IR')} محصول در نتایج فعلی</p></footer>
    </form>;
}
