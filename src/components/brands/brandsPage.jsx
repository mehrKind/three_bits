// =============================================================================
// FILE: brands.jsx
// =============================================================================
import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { Award } from 'react-feather';
import InfiniteScroll from 'react-infinite-scroll-component';
// api
import { getBrands } from '../../api/brandsApi.js';
import { getAllProducts } from '../../api/productsApi.js';
import { getCategories } from '../../api/categoriesApi.js';
import categoriesData from '../../../public/jsons/menuCategories.json';

import { Breadcrumb } from '../../utils/helpers/breadcrumb';
import brandsPageSkeleton from '../skeleton/BrandsPageSkeleton/brandsPageSkeleton.jsx';
import brandsHero from './brandsHero';
import brandsStats from './brandsStats';
import brandsCategoryTabs from './brandsCategoryTabs';
import brandsFilterBar from './brandsFilterBar';
import brandsGrid from './brandsGrid';
import brandsFeatured from './brandsFeatured';
import brandsEmpty from './brandsEmpty';
import { toast } from 'react-toastify';

const ITEMS_PER_LOAD = 10;

const BrandsPage = () => {
    // =========================================================================
    // STATE
    // =========================================================================
    const [isLoading, setIsLoading] = useState(true);
    const [viewMode, setViewMode] = useState('grid');
    const [searchQuery, setSearchQuery] = useState('');
    const [activeCategory, setActiveCategory] = useState('');
    const [sortBy, setSortBy] = useState('popular');
    const [displayCount, setDisplayCount] = useState(ITEMS_PER_LOAD); // تعداد نمایشی

    // =========================================================================
    // DATA
    // =========================================================================
    const [allBrands, setAllBrands] = useState([]);
    const [allProducts, setAllProducts] = useState([]);
    const [allCategories, setAllCategories] = useState([]);

    // =========================================================================
    // COMPUTED: برندها با اطلاعات کامل
    // =========================================================================
    const enrichedBrands = useMemo(() => {
        return allBrands.map(brand => {
            const brandProducts = allProducts.filter(p => p.brandId === brand.id);
            const categoriesSet = new Set(brandProducts.map(p => p.categoryId));
            const avgRating = brandProducts.length
                ? brandProducts.reduce((sum, p) => sum + (p.rating || 0), 0) / brandProducts.length
                : 0;

            return {
                ...brand,
                productsCount: brandProducts.length,
                categoriesCount: categoriesSet.size,
                avgRating: Math.round(avgRating * 10) / 10,
                hasProducts: brandProducts.length > 0,
                isFeatured: brand.featured || brandProducts.length >= 8
            };
        });
    }, [allBrands, allProducts]);

    // =========================================================================
    // FILTERED + SORTED
    // =========================================================================
    const filteredBrands = useMemo(() => {
        let result = [...enrichedBrands];

        if (searchQuery.trim()) {
            const q = searchQuery.toLowerCase().trim();
            result = result.filter(b =>
                b.name.toLowerCase().includes(q) ||
                (b.description && b.description.toLowerCase().includes(q))
            );
        }

        if (activeCategory) {
            const brandIdsInCat = allProducts
                .filter(p => p.categoryId === parseInt(activeCategory))
                .map(p => p.brandId);
            const uniqueIds = [...new Set(brandIdsInCat)];
            result = result.filter(b => uniqueIds.includes(b.id));
        }

        const sorters = {
            alphabet: (a, b) => a.name.localeCompare(b.name, 'fa'),
            products: (a, b) => b.productsCount - a.productsCount,
            rating: (a, b) => b.avgRating - a.avgRating,
            categories: (a, b) => b.categoriesCount - a.categoriesCount,
            popular: (a, b) => (b.isFeatured ? 1 : 0) - (a.isFeatured ? 1 : 0) || b.productsCount - a.productsCount
        };

        result.sort(sorters[sortBy] || sorters.popular);

        return result;
    }, [enrichedBrands, searchQuery, activeCategory, sortBy, allProducts]);

    // =========================================================================
    // برندهای ویژه
    // =========================================================================
    const featuredBrands = useMemo(() =>
            enrichedBrands.filter(b => b.isFeatured).slice(0, 12),
        [enrichedBrands]
    );

    // =========================================================================
    // آمار
    // =========================================================================
    const stats = useMemo(() => ({
        totalBrands: allBrands.length,
        totalProducts: allProducts.length,
        totalCategories: allCategories.length,
        activeBrands: enrichedBrands.filter(b => b.hasProducts).length
    }), [allBrands, allProducts, allCategories, enrichedBrands]);

    // =========================================================================
    // EFFECTS
    // =========================================================================

    const [catalogRevision, setCatalogRevision] = useState(0);
    useEffect(() => {
        const refresh = () => setCatalogRevision(n => n + 1);
        window.addEventListener('catalog-updated', refresh);
        return () => window.removeEventListener('catalog-updated', refresh);
    }, []);
    useEffect(() => {
        let isMounted = true;

        const loadData = async () => {
            setIsLoading(true);

            try {
                const [brandsResponse, productsResponse, categoriesResponse] =
                    await Promise.all([
                        getBrands(),
                        getAllProducts({ page_size: 48 }),
                        getCategories(),
                    ]);

                if (!isMounted) return;

                setAllBrands(
                    Array.isArray(brandsResponse.data)
                        ? brandsResponse.data
                        : []
                );

                setAllProducts(
                    Array.isArray(productsResponse.data)
                        ? productsResponse.data.map((product) => ({
                            ...product,
                            brandId: product.brand,
                            categoryId: product.category,
                            rating: Number(product.rating || 0),
                        }))
                        : []
                );

                setAllCategories(
                    Array.isArray(categoriesResponse.data)
                        ? categoriesResponse.data
                        : []
                );
            } catch (error) {
                console.error("Error loading brands page:", error);

                if (isMounted) {
                    toast.error("دریافت اطلاعات برندها با خطا مواجه شد.");
                }
            } finally {
                if (isMounted) {
                    setIsLoading(false);
                }
            }
        };

        window.scrollTo(0, 0);
        loadData();

        return () => {
            isMounted = false;
        };
    }, [catalogRevision]);

    // با تغییر فیلترها یا مرتب‌سازی، تعداد نمایش را ریست کن
    useEffect(() => {
        setDisplayCount(ITEMS_PER_LOAD);
    }, [searchQuery, activeCategory, sortBy]);

    // =========================================================================
    // HANDLERS
    // =========================================================================
    const handleSearch = useCallback((query) => {
        setSearchQuery(query);
    }, []);

    const handleCategoryChange = useCallback((catId) => {
        setActiveCategory(prev => prev === catId ? '' : catId);
    }, []);

    const handleClearFilters = useCallback(() => {
        setSearchQuery('');
        setActiveCategory('');
        setSortBy('popular');
        toast.success('فیلترها پاک شدند');
    }, []);

    const hasActiveFilters = searchQuery || activeCategory || sortBy !== 'popular';

    // =========================================================================
    // Infinite Scroll helpers
    // =========================================================================
    const visibleBrands = useMemo(() => {
        return filteredBrands.slice(0, displayCount);
    }, [filteredBrands, displayCount]);

    const hasMore = displayCount < filteredBrands.length;

    const fetchMoreData = () => {
        setTimeout(() => {
            setDisplayCount(prev => Math.min(prev + ITEMS_PER_LOAD, filteredBrands.length));
        }, 500);
    };

    // =========================================================================
    // RENDER
    // =========================================================================
    if (isLoading) return React.createElement(brandsPageSkeleton);

    return (
        <div className="min-h-screen bg-gray-50 dark:bg-[#0a0a0a]">
            <div className="container mx-auto px-3 sm:px-4 lg:px-6 py-4">

                {/* Breadcrumb */}
                <Breadcrumb items={[{ title: "برندها", link: "/brands", icon: Award }]} />

                {/* Hero with Search */}
                {React.createElement(brandsHero, {
                    totalBrands: stats.totalBrands,
                    searchQuery,
                    onSearch: handleSearch,
                    onClear: () => handleSearch('')
                })}

                {/* Stats */}
                {React.createElement(brandsStats, { stats })}

                {/* Category Tabs */}
                {React.createElement(brandsCategoryTabs, {
                    categories: allCategories,
                    activeCategory,
                    onSelect: handleCategoryChange
                })}

                {/* Filter Bar */}
                {React.createElement(brandsFilterBar, {
                    sortBy,
                    onSortChange: setSortBy,
                    viewMode,
                    onViewModeChange: setViewMode,
                    totalResults: filteredBrands.length,
                    hasActiveFilters,
                    onClearFilters: handleClearFilters
                })}

                {/* Featured Brands Slider */}
                {!searchQuery && !activeCategory && featuredBrands.length > 0 && (
                    React.createElement(brandsFeatured, { brands: featuredBrands })
                )}

                {/* Brands Grid with Infinite Scroll */}
                {filteredBrands.length > 0 ? (
                    <InfiniteScroll
                        dataLength={visibleBrands.length}
                        next={fetchMoreData}
                        hasMore={hasMore}
                        scrollThreshold="300px"
                        style={{ overflow: 'visible' }}
                        loader={
                            <div className="flex justify-center py-6">
                                <div className="w-8 h-8 border-4 border-[#002874] border-t-transparent rounded-full animate-spin" />
                            </div>
                        }
                        endMessage={
                            <p className="text-center text-gray-500 dark:text-gray-400 text-sm py-6">
                                همه برندها نمایش داده شد.
                            </p>
                        }
                    >
                        {React.createElement(brandsGrid, { brands: visibleBrands, viewMode })}
                    </InfiniteScroll>
                ) : (
                    React.createElement(brandsEmpty, { onClear: handleClearFilters })
                )}

            </div>
        </div>
    );
};

export default BrandsPage;