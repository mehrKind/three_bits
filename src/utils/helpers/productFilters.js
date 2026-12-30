const ordering = {newest: '-created_at', oldest: 'created_at', cheapest: 'price', expensive: '-price', discounted: '-discount'};
const splitIds = value => [...new Set((value || '').split(',').map(id => id.trim()).filter(Boolean))];
export const normalizePriceInput = value => String(value ?? '').replace(/[۰-۹]/g, char => String('۰۱۲۳۴۵۶۷۸۹'.indexOf(char))).replace(/[٠-٩]/g, char => String('٠١٢٣٤٥٦٧٨٩'.indexOf(char))).replace(/[,٬\s]/g, '');
export function readProductFilters(params) {
    const requestedSort = params.get('sort') || Object.keys(ordering).find(key => ordering[key] === params.get('ordering'));
    const requestedPage = params.get('page') || '1';
    return {
        query: params.get('q') || params.get('search') || '',
        page: /^[0-9]+$/.test(requestedPage) && Number.isSafeInteger(Number(requestedPage)) && Number(requestedPage) > 0 ? Number(requestedPage) : 1,
        sort: Object.hasOwn(ordering, requestedSort) ? requestedSort : 'newest',
        categories: splitIds(params.get('categories') || params.get('category')),
        brands: splitIds(params.get('brands') || params.get('brand')),
        minPrice: normalizePriceInput(params.get('minPrice') || params.get('min_price')),
        maxPrice: normalizePriceInput(params.get('maxPrice') || params.get('max_price')),
        onlyAvailable: ['true', '1'].includes(params.get('available') || params.get('in_stock')),
        onlyDiscounted: ['true', '1'].includes(params.get('discounted')) || params.get('amazing') === 'true',
    };
}
export function productApiParams(filters) {
    const params = {page: filters.page, page_size: 12, ordering: ordering[filters.sort] || ordering.newest};
    if (filters.query.trim()) params.search = filters.query.trim();
    if (filters.categories.length) params.categories = filters.categories.join(',');
    if (filters.brands.length) params.brands = filters.brands.join(',');
    if (filters.minPrice !== '') params.min_price = filters.minPrice;
    if (filters.maxPrice !== '') params.max_price = filters.maxPrice;
    if (filters.onlyAvailable) params.in_stock = 'true';
    if (filters.onlyDiscounted) params.discounted = 'true';
    return params;
}
export function priceFilterError(filters) {
    for (const value of [filters.minPrice, filters.maxPrice]) {
        if (value !== '' && (!/^[0-9]+(?:\.[0-9]+)?$/.test(value) || !Number.isFinite(Number(value)) || Number(value) > 999999999999999)) return 'قیمت معتبر و غیرمنفی وارد کنید.';
    }
    if (filters.minPrice !== '' && filters.maxPrice !== '' && Number(filters.minPrice) > Number(filters.maxPrice)) return 'حداکثر قیمت باید از حداقل قیمت بیشتر یا با آن برابر باشد.';
    return '';
}
export function productFilterParams(filters) {
    const params = new URLSearchParams();
    if (filters.query.trim()) params.set('q', filters.query.trim());
    if (filters.categories.length) params.set('categories', filters.categories.join(','));
    if (filters.brands.length) params.set('brands', filters.brands.join(','));
    if (filters.minPrice !== '') params.set('minPrice', filters.minPrice);
    if (filters.maxPrice !== '') params.set('maxPrice', filters.maxPrice);
    if (filters.onlyAvailable) params.set('available', 'true');
    if (filters.onlyDiscounted) params.set('discounted', 'true');
    if (filters.sort !== 'newest') params.set('sort', filters.sort);
    return params;
}
