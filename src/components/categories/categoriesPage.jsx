// =============================================================================
// FILE: categories.jsx
// =============================================================================
import React, {
    useState,
    useEffect,
    useMemo,
    useCallback
} from 'react';

import { Grid } from 'react-feather';
import InfiniteScroll from 'react-infinite-scroll-component';
import { toast } from 'react-toastify';

import { getCategories } from '../../api/categoriesApi';
import { getAllProducts } from '../../api/productsApi';

import { Breadcrumb } from '../../utils/helpers/breadcrumb';
import CategoriesPageSkeleton from '../skeleton/CategoriesPageSkeleton/CategoriesPageSkeleton.jsx';
import CategoriesHero from './categoriesHero';
import CategoriesStats from './categoriesStats';
import CategoriesFilterBar from './categoriesFilterBar';
import CategoriesGrid from './categoriesGrid';
import CategoriesFeatured from './categoriesFeatured';
import CategoriesEmpty from './categoriesEmpty';

const ITEMS_PER_LOAD = 10;

// استخراج آرایه از پاسخ API
const getResponseItems = (response) => {
    if (Array.isArray(response?.data)) {
        return response.data;
    }

    if (Array.isArray(response?.data?.results)) {
        return response.data.results;
    }

    if (Array.isArray(response?.results)) {
        return response.results;
    }

    return [];
};

const CategoriesPage = () => {
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState('');

    const [allCategories, setAllCategories] = useState([]);
    const [allProducts, setAllProducts] = useState([]);
    const [totalProducts, setTotalProducts] = useState(0);

    const [viewMode, setViewMode] = useState('grid');
    const [searchQuery, setSearchQuery] = useState('');
    const [sortBy, setSortBy] = useState('popular');
    const [displayCount, setDisplayCount] = useState(ITEMS_PER_LOAD);

    // دریافت دسته‌بندی‌ها و محصولات از بک‌اند
    const [catalogRevision, setCatalogRevision] = useState(0);
    useEffect(() => {
        const refresh = () => setCatalogRevision(n => n + 1);
        window.addEventListener('catalog-updated', refresh);
        return () => window.removeEventListener('catalog-updated', refresh);
    }, []);
    useEffect(() => {
        let cancelled = false;

        const loadData = async () => {
            setIsLoading(true);
            setError('');

            try {
                const [categoriesResponse, productsResponse] =
                    await Promise.all([
                        getCategories(),
                        getAllProducts({
                            page: 1,
                            page_size: 1000
                        })
                    ]);

                if (cancelled) return;

                const categories = getResponseItems(categoriesResponse);
                const products = getResponseItems(productsResponse);

                setAllCategories(categories);
                setAllProducts(products);

                setTotalProducts(
                    productsResponse?.pagination?.count ??
                    productsResponse?.count ??
                    products.length
                );
            } catch (err) {
                if (cancelled) return;

                console.error('Error loading categories page:', err);

                setError('دریافت اطلاعات دسته‌بندی‌ها با خطا مواجه شد.');
                toast.error('دریافت اطلاعات دسته‌بندی‌ها ناموفق بود.');
            } finally {
                if (!cancelled) {
                    setIsLoading(false);
                }
            }
        };

        loadData();
        window.scrollTo(0, 0);

        return () => {
            cancelled = true;
        };
    }, [catalogRevision]);

    // ساخت اطلاعات تکمیلی دسته‌بندی‌ها با داده‌های واقعی
    const enrichedCategories = useMemo(() => {
        return allCategories.map((category) => {
            const categoryProducts = allProducts.filter((product) => {
                const productCategoryId =
                    product.category?.id ??
                    product.category_id ??
                    product.categoryId ??
                    product.category;

                return String(productCategoryId) === String(category.id);
            });

            const brandIds = categoryProducts
                .map((product) =>
                    product.brand?.id ??
                    product.brand_id ??
                    product.brandId ??
                    product.brand
                )
                .filter((id) => id !== null && id !== undefined && id !== '');

            const subcategories =
                category.subcategories ??
                category.children ??
                [];

            return {
                ...category,
                productsCount:
                    category.products_count ??
                    category.productsCount ??
                    categoryProducts.length,

                subcategories,
                subcategoriesCount: subcategories.length,

                brandsCount: new Set(brandIds.map(String)).size,

                // امتیاز را فقط از داده واقعی موجود محاسبه می‌کنیم.
                avgRating: null,

                hasProducts: categoryProducts.length > 0,

                isFeatured: Boolean(
                    category.is_featured ??
                    category.featured ??
                    false
                )
            };
        });
    }, [allCategories, allProducts]);

    // جست‌وجو و مرتب‌سازی
    const filteredCategories = useMemo(() => {
        let result = [...enrichedCategories];

        if (searchQuery.trim()) {
            const query = searchQuery.toLocaleLowerCase('fa').trim();

            result = result.filter((category) => {
                const name = String(category.name ?? '').toLocaleLowerCase('fa');

                const subcategoriesMatch = category.subcategories.some(
                    (subcategory) =>
                        String(subcategory.name ?? '')
                            .toLocaleLowerCase('fa')
                            .includes(query)
                );

                return name.includes(query) || subcategoriesMatch;
            });
        }

        const sorters = {
            alphabet: (a, b) =>
                String(a.name ?? '').localeCompare(
                    String(b.name ?? ''),
                    'fa'
                ),

            products: (a, b) =>
                b.productsCount - a.productsCount,

            brands: (a, b) =>
                b.brandsCount - a.brandsCount,

            rating: (a, b) =>
                (b.avgRating ?? -1) - (a.avgRating ?? -1),

            popular: (a, b) =>
                Number(b.isFeatured) - Number(a.isFeatured) ||
                b.productsCount - a.productsCount
        };

        result.sort(sorters[sortBy] || sorters.popular);

        return result;
    }, [enrichedCategories, searchQuery, sortBy]);

    // دسته‌بندی‌های ویژه؛ فقط موارد مشخص‌شده در بک‌اند
    const featuredCategories = useMemo(
        () => enrichedCategories
            .filter((category) => category.isFeatured)
            .slice(0, 12),
        [enrichedCategories]
    );

    // آمار صفحه
    const stats = useMemo(() => ({
        totalCategories: allCategories.length,
        totalProducts,
        totalBrands: new Set(
            allProducts
                .map((product) =>
                    product.brand?.id ??
                    product.brand_id ??
                    product.brandId ??
                    product.brand
                )
                .filter((id) => id !== null && id !== undefined && id !== '')
                .map(String)
        ).size,

        activeCategories: enrichedCategories.filter(
            (category) => category.hasProducts
        ).length
    }), [
        allCategories,
        allProducts,
        totalProducts,
        enrichedCategories
    ]);

    // بازگشت به ابتدای لیست بعد از تغییر فیلتر
    useEffect(() => {
        setDisplayCount(ITEMS_PER_LOAD);
    }, [searchQuery, sortBy]);

    const visibleCategories = useMemo(
        () => filteredCategories.slice(0, displayCount),
        [filteredCategories, displayCount]
    );

    const hasMore = displayCount < filteredCategories.length;

    const fetchMoreData = useCallback(() => {
        setDisplayCount((previous) =>
            Math.min(
                previous + ITEMS_PER_LOAD,
                filteredCategories.length
            )
        );
    }, [filteredCategories.length]);

    const handleSearch = useCallback((query) => {
        setSearchQuery(query);
    }, []);

    const handleClearFilters = useCallback(() => {
        setSearchQuery('');
        setSortBy('popular');
        toast.success('فیلترها پاک شدند');
    }, []);

    const hasActiveFilters = Boolean(
        searchQuery || sortBy !== 'popular'
    );

    if (isLoading) {
        return <CategoriesPageSkeleton />;
    }

    if (error && allCategories.length === 0) {
        return (
            <div className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a]">
                <div className="container mx-auto px-4 py-16 text-center">
                    <p className="text-red-500 mb-4">{error}</p>

                    <button
                        onClick={() => window.location.reload()}
                        className="px-5 py-2 rounded-lg bg-[#002874] text-white"
                    >
                        تلاش مجدد
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a]">
            <div className="container mx-auto px-3 sm:px-4 lg:px-6 py-4">

                <Breadcrumb
                    items={[
                        {
                            title: 'دسته‌بندی‌ها',
                            link: '/categories',
                            icon: Grid
                        }
                    ]}
                />

                {React.createElement(CategoriesHero, {
                    totalCategories: stats.totalCategories,
                    searchQuery,
                    onSearch: handleSearch,
                    onClear: () => handleSearch('')
                })}

                {React.createElement(CategoriesStats, { stats })}

                {React.createElement(CategoriesFilterBar, {
                    sortBy,
                    onSortChange: setSortBy,
                    viewMode,
                    onViewModeChange: setViewMode,
                    totalResults: filteredCategories.length,
                    hasActiveFilters,
                    onClearFilters: handleClearFilters
                })}

                {!searchQuery && featuredCategories.length > 0 && (
                    React.createElement(CategoriesFeatured, {
                        categories: featuredCategories
                    })
                )}

                {filteredCategories.length > 0 ? (
                    <InfiniteScroll
                        dataLength={visibleCategories.length}
                        next={fetchMoreData}
                        hasMore={hasMore}
                        loader={
                            <div className="flex justify-center py-6">
                                <div className="w-8 h-8 border-4 border-[#002874] border-t-transparent rounded-full animate-spin" />
                            </div>
                        }
                        endMessage={
                            <p className="text-center text-gray-500 dark:text-gray-400 text-sm py-6">
                                همه دسته‌بندی‌ها نمایش داده شد.
                            </p>
                        }
                        scrollThreshold="300px"
                    >
                        {React.createElement(CategoriesGrid, {
                            categories: visibleCategories,
                            viewMode
                        })}
                    </InfiniteScroll>
                ) : (
                    <CategoriesEmpty onClear={handleClearFilters} />
                )}
            </div>
        </div>
    );
};

export default CategoriesPage;
