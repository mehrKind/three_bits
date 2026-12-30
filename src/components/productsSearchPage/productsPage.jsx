import { useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { Filter, X, Grid, List, Search } from 'react-feather';
import { toast } from 'react-toastify';
import client from '../../constants/axios-interceptor';
import { getCategories } from '../../api/categoriesApi';
import { getBrands } from '../../api/brandsApi';
import { normalizeCatalogProduct } from '../../api/catalogProducts';
import { addProductToCart } from '../../utils/helpers/addProductToCart';
import { readProductFilters, productApiParams, productFilterParams, priceFilterError } from '../../utils/helpers/productFilters';
import ProductsFilterSidebar from './productsFilterSidebar';
import ProductsSortBar from './productsSortBar';
import ProductsGrid from './productsGrid';
import ProductsPagination from './productsPagination';
import { CheckoutError } from '../checkout/CheckoutSummary';

function ProductsContent({viewMode, setViewMode}) {
    const [params, setParams] = useSearchParams();
    const applied = readProductFilters(params);
    const [draft, setDraft] = useState(applied);
    const [query, setQuery] = useState(applied.query);
    const [mobileOpen, setMobileOpen] = useState(false);
    const [formError, setFormError] = useState('');
    const categories = useQuery({queryKey: ['filter-categories'], queryFn: async () => (await getCategories()).data, staleTime: 60000});
    const brands = useQuery({queryKey: ['filter-brands'], queryFn: async () => (await getBrands()).data, staleTime: 60000});
    const apiParams = productApiParams(applied);
    const results = useQuery({queryKey: ['filtered-products', apiParams], queryFn: async ({signal}) => {
        const response = await client.get('/catalog/products/', {params: apiParams, signal});
        return response.data;
    }, retry: false});
    const products = (results.data?.data || []).map(product => {
        const normalized = normalizeCatalogProduct(product);
        return {...normalized, price: Number(product.price).toLocaleString('fa-IR'), oldPrice: normalized.oldPrice ? Number(normalized.oldPrice).toLocaleString('fa-IR') : null};
    });
    const count = results.data?.pagination?.count || 0;
    const totalPages = results.data?.pagination?.total_pages || 1;
    const changeParams = updates => {
        const next = new URLSearchParams(params);
        Object.entries(updates).forEach(([key, value]) => {if (value === '' || value === null) next.delete(key); else next.set(key, String(value));});
        setParams(next);
        window.scrollTo(0, 0);
    };
    const apply = () => {
        const error = priceFilterError(draft);
        setFormError(error);
        if (error) return;
        setMobileOpen(false);
        setParams(productFilterParams({...draft, query: applied.query, sort: applied.sort}));
    };
    const clearAll = () => {setMobileOpen(false); setParams({});};
    const tags = [
        ...applied.categories.map(id => `دسته: ${(categories.data || []).find(item => String(item.id) === id)?.name || id}`),
        ...applied.brands.map(id => `برند: ${(brands.data || []).find(item => String(item.id) === id)?.name || id}`),
        ...(applied.minPrice !== '' ? [`از ${Number(applied.minPrice).toLocaleString('fa-IR')} تومان`] : []),
        ...(applied.maxPrice !== '' ? [`تا ${Number(applied.maxPrice).toLocaleString('fa-IR')} تومان`] : []),
        ...(applied.onlyAvailable ? ['فقط موجود'] : []), ...(applied.onlyDiscounted ? ['فقط تخفیف‌دار'] : []),
    ];
    const optionError = categories.error || brands.error;
    const sidebarProps = {
        categories: (categories.data || []).map(item => ({...item, name: item.parent_name ? `${item.parent_name} / ${item.name}` : item.name})),
        brands: brands.data || [], tempFilters: draft,
        onTempFilterChange: updates => {setDraft(previous => ({...previous, ...updates})); setFormError('');},
        onApply: apply, onClearAll: clearAll, totalResults: count,
        loading: categories.isPending || brands.isPending, error: formError,
    };
    return <div dir="rtl" className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a] px-4 py-6"><div className="max-w-[1440px] mx-auto">
        <nav className="text-xs text-gray-500 mb-4"><Link to="/">خانه</Link><span className="mx-2">/</span>همه محصولات</nav>
        <section className="bg-white dark:bg-[#111] border border-gray-200 dark:border-gray-800 rounded-2xl p-5 mb-5">
            <div className="flex flex-wrap justify-between items-center gap-4"><div><h1 className="text-xl font-bold dark:text-white">{applied.query ? `نتایج جستجو برای «${applied.query}»` : 'همه محصولات'}</h1><p className="text-sm text-gray-500 mt-2" aria-live="polite">{results.isPending ? 'در حال دریافت محصولات…' : `${count.toLocaleString('fa-IR')} محصول یافت شد`}</p></div>
                <div className="flex items-center gap-2"><button onClick={() => setMobileOpen(true)} className="lg:hidden flex items-center gap-2 bg-gray-100 dark:bg-gray-800 dark:text-white rounded-lg p-2"><Filter size={16}/>فیلترها {tags.length > 0 && `(${tags.length})`}</button><button aria-label="نمایش شبکه‌ای" aria-pressed={viewMode === 'grid'} onClick={() => setViewMode('grid')} className="p-2 rounded-lg bg-gray-100 dark:bg-gray-800 dark:text-white"><Grid size={16}/></button><button aria-label="نمایش لیستی" aria-pressed={viewMode === 'list'} onClick={() => setViewMode('list')} className="p-2 rounded-lg bg-gray-100 dark:bg-gray-800 dark:text-white"><List size={16}/></button></div>
            </div>
            <form onSubmit={event => {event.preventDefault(); setParams(productFilterParams({...applied, query}));}} className="flex gap-2 mt-4 max-w-xl"><input aria-label="جستجو در محصولات" value={query} onChange={event => setQuery(event.target.value)} placeholder="نام، مدل یا کد کالا…" className="flex-1 min-w-0 p-2 border dark:border-gray-700 rounded-lg dark:bg-gray-800 dark:text-white"/><button className="flex items-center gap-2 px-4 rounded-lg bg-[#002874] text-white" type="submit"><Search size={16}/>جستجو</button></form>
            {tags.length > 0 && <div className="flex flex-wrap items-center gap-2 mt-4">{tags.map(tag => <span key={tag} className="text-xs text-blue-800 bg-blue-50 rounded-lg px-2 py-1">{tag}</span>)}<button onClick={clearAll} className="text-xs text-red-600">حذف همه</button></div>}
        </section>
        {optionError && <CheckoutError message={`دریافت گزینه‌های فیلتر ناموفق بود: ${optionError.message}`} onRetry={() => {categories.refetch(); brands.refetch();}}/>}
        <div className="flex items-start gap-5"><aside className="hidden lg:block w-72 shrink-0 sticky top-24"><ProductsFilterSidebar {...sidebarProps}/></aside>
            <main className="min-w-0 flex-1">
                <ProductsSortBar sortBy={applied.sort} onSortChange={sort => changeParams({sort, page: 1})} totalProducts={count} showingProducts={products.length} currentPage={applied.page} totalPages={totalPages} onPageChange={page => changeParams({page})}/>
                {results.isPending ? <div role="status" className="p-8 text-center text-gray-500">در حال دریافت محصولات…</div> : results.error ? <CheckoutError message={results.error.message} onRetry={() => results.error.response?.status === 404 && applied.page > 1 ? changeParams({page: 1}) : results.refetch()}/> : products.length ? <>
                    <ProductsGrid products={products} viewMode={viewMode} onAddToCart={addProductToCart} onToggleWishlist={() => toast.info('علاقه‌مندی‌ها هنوز فعال نشده است.')}/>
                    <div className="mt-6"><ProductsPagination currentPage={applied.page} totalPages={totalPages} onPageChange={page => changeParams({page})}/></div>
                </> : <div className="p-10 bg-white dark:bg-[#111] border dark:border-gray-800 rounded-2xl text-center"><h2 className="font-bold dark:text-white">محصولی با این شرایط پیدا نشد</h2><button className="mt-4 text-blue-700" onClick={clearAll}>نمایش همه محصولات</button></div>}
            </main>
        </div>
        {mobileOpen && <div className="fixed inset-0 z-[100] lg:hidden"><button aria-label="بستن فیلترها" className="absolute inset-0 bg-black/50" onClick={() => setMobileOpen(false)}/><div role="dialog" aria-modal="true" aria-label="فیلتر محصولات" className="absolute inset-y-0 right-0 w-80 max-w-[90vw] overflow-y-auto bg-white dark:bg-[#111] p-4"><button aria-label="بستن پنجره فیلتر" onClick={() => setMobileOpen(false)} className="p-2 mb-3 dark:text-white"><X size={20}/></button><ProductsFilterSidebar {...sidebarProps}/></div></div>}
    </div></div>;
}
export default function ProductsPage() {
    const location = useLocation();
    const [viewMode, setViewMode] = useState('grid');
    return <ProductsContent key={location.key} viewMode={viewMode} setViewMode={setViewMode}/>;
}
