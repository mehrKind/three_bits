import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { LazyLoadImage } from 'react-lazy-load-image-component';
import { ShoppingBag, Heart, Star } from 'react-feather';
import 'react-lazy-load-image-component/src/effects/blur.css';

// =====================================================
// API configuration
// =====================================================

// VITE_API_BASE_URL example:
// http://127.0.0.1:8000/api/v1
//
// Image URLs are served from the Django server root,
// not from the /api/v1 endpoint.

const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL ||
    'http://127.0.0.1:8000/api/v1';

const API_SERVER_URL = API_BASE_URL.replace(/\/api\/v1\/?$/, '');

// =====================================================
// Helpers
// =====================================================

const getProductImage = (product) => {
    const primaryImage =
        product.images?.find((img) => img.is_primary) ||
        product.images?.[0];

    const image = primaryImage?.image;

    if (!image) return null;

    if (/^https?:\/\//i.test(image)) {
        return image;
    }

    return `${API_SERVER_URL}/${image.replace(/^\/+/, '')}`;
};

const formatPrice = (price) => {
    if (price === null || price === undefined || price === '') {
        return '—';
    }

    const numericPrice = Number(price);

    if (!Number.isFinite(numericPrice)) {
        return '—';
    }

    return numericPrice.toLocaleString('fa-IR');
};

const getOldPrice = (product) =>
    product.old_price ?? product.oldPrice ?? null;

const getDiscountPercentage = (product) => {
    const oldPrice = Number(getOldPrice(product));
    const currentPrice = Number(product.price);

    if (
        getOldPrice(product) === null ||
        getOldPrice(product) === '' ||
        !Number.isFinite(oldPrice) ||
        !Number.isFinite(currentPrice) ||
        oldPrice <= currentPrice ||
        oldPrice <= 0
    ) {
        return 0;
    }

    return Math.round(((oldPrice - currentPrice) / oldPrice) * 100);
};

// =====================================================
// Image component
// =====================================================

const ProductImage = ({ product, className, placeholderClassName }) => {
    const [hasError, setHasError] = useState(false);

    const imageUrl = getProductImage(product);

    if (!imageUrl || hasError) {
        return (
            <div
                className={`${placeholderClassName} flex items-center justify-center text-xs text-gray-400`}
            >
                بدون تصویر
            </div>
        );
    }

    return (
        <LazyLoadImage
            src={imageUrl}
            alt={
                product.images?.find((img) => img.is_primary)?.alt ||
                product.name ||
                'تصویر محصول'
            }
            effect="blur"
            className={className}
            onError={() => setHasError(true)}
        />
    );
};

// =====================================================
// Star rating
// =====================================================

const StarRating = ({ rating }) => {
    const numericRating = Number(rating);
    const hasRating =
        rating !== null &&
        rating !== undefined &&
        rating !== '' &&
        Number.isFinite(numericRating) &&
        numericRating > 0;

    return (
        <div
            className="flex items-center gap-0.5"
            aria-label={
                hasRating
                    ? `امتیاز ${numericRating} از 5`
                    : 'امتیاز ثبت نشده'
            }
        >
            {[1, 2, 3, 4, 5].map((i) => (
                <Star
                    key={i}
                    size={12}
                    className={
                        hasRating && i <= Math.floor(numericRating)
                            ? 'text-amber-400 fill-amber-400'
                            : 'text-gray-300 dark:text-gray-600'
                    }
                />
            ))}

            <span className="text-[10px] text-gray-500 dark:text-gray-400 ml-0.5">
                {hasRating ? numericRating : '—'}
            </span>
        </div>
    );
};

// =====================================================
// Category product card
// =====================================================

const CategoryProductCard = ({
    product,
    viewMode,
    onAddToCart,
    onToggleWishlist,
}) => {
    const navigate = useNavigate();
    const [isHovered, setIsHovered] = useState(false);

    const price = formatPrice(product.price);
    const oldPrice = getOldPrice(product);
    const formattedOldPrice = formatPrice(oldPrice);
    const discountPercentage = getDiscountPercentage(product);

    const rating = product.rating ?? null;

    const goToProduct = () => {
        navigate(`/product/${product.id}`);
    };

    const handleWishlist = (e) => {
        e.stopPropagation();
        onToggleWishlist?.(product.id);
    };

    const handleAddToCart = (e) => {
        e.stopPropagation();
        onAddToCart?.(product);
    };

    const oldPriceElement =
        oldPrice !== null &&
        oldPrice !== undefined &&
        oldPrice !== '' &&
        Number(oldPrice) > Number(product.price);

    // -------------------------------------------------
    // List view
    // -------------------------------------------------

    if (viewMode === 'list') {
        return (
            <div
                onClick={goToProduct}
                onMouseEnter={() => setIsHovered(true)}
                onMouseLeave={() => setIsHovered(false)}
                className="cursor-pointer group bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-3 flex gap-4 hover:shadow-lg transition-all duration-300"
            >
                <div className="w-20 h-20 sm:w-24 sm:h-24 flex-shrink-0 rounded-xl bg-gray-50 dark:bg-gray-800 overflow-hidden">
                    <ProductImage
                        product={product}
                        className="w-full h-full object-contain p-2"
                        placeholderClassName="w-full h-full"
                    />
                </div>

                <div className="flex-1 min-w-0 flex flex-col justify-between">
                    <div>
                        <h3 className="text-sm font-medium text-gray-800 dark:text-gray-200 line-clamp-1 group-hover:text-[#002874] dark:group-hover:text-[#4C6FB6] transition-colors">
                            {product.name}
                        </h3>

                        <StarRating rating={rating} />
                    </div>

                    <div className="flex items-end justify-between mt-2">
                        <div>
                            {oldPriceElement && (
                                <span className="text-[10px] text-gray-400 line-through block">
                                    {formattedOldPrice}
                                </span>
                            )}

                            <span className="font-bold text-sm text-gray-900 dark:text-white">
                                {price} تومان
                            </span>
                        </div>

                        <button
                            type="button"
                            onClick={handleAddToCart}
                            aria-label={`افزودن ${product.name} به سبد خرید`}
                            className="p-2 rounded-lg bg-[#002874] text-white hover:bg-[#001d5a] transition-colors"
                        >
                            <ShoppingBag size={16} />
                        </button>
                    </div>
                </div>
            </div>
        );
    }

    // -------------------------------------------------
    // Grid view
    // -------------------------------------------------

    return (
        <div
            onClick={goToProduct}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
            className="relative cursor-pointer group h-full"
        >
            <div
                className={`relative p-2 sm:p-3 rounded-xl sm:rounded-2xl transition-all duration-300 h-full flex flex-col bg-white dark:bg-[#111111] border border-gray-100 dark:border-gray-800 ${
                    isHovered
                        ? 'shadow-lg sm:shadow-xl shadow-[#002874]/10 dark:shadow-[#4C6FB6]/20 -translate-y-1 border-[#002874]/20 dark:border-[#4C6FB6]/30'
                        : 'shadow-sm hover:shadow-md'
                }`}
            >
                {/* Product labels */}
                <div className="absolute top-1 sm:top-2 start-1 sm:start-2 end-1 sm:end-2 flex items-start justify-between z-10">
                    <div />

                    <div className="flex flex-col gap-0.5 items-end">
                        {product.is_new === true || product.isNew === true ? (
                            <span className="bg-emerald-500 text-white text-[8px] sm:text-[10px] font-bold px-1 py-0.5 rounded-md">
                                جدید
                            </span>
                        ) : null}

                        {discountPercentage > 0 && (
                            <span className="bg-red-500 text-white text-[8px] sm:text-[10px] font-bold px-1 py-0.5 rounded-md">
                                {discountPercentage}٪
                            </span>
                        )}
                    </div>
                </div>

                {/* Wishlist */}
                <button
                    type="button"
                    onClick={handleWishlist}
                    aria-label={`افزودن ${product.name} به علاقه‌مندی‌ها`}
                    className={`absolute top-12 sm:top-14 end-2 z-10 p-1 sm:p-1.5 rounded-full transition-all duration-300 ${
                        isHovered
                            ? 'opacity-100 translate-y-0'
                            : 'opacity-0 translate-y-1'
                    } bg-white/90 dark:bg-[#111]/90 backdrop-blur-sm hover:bg-red-50 dark:hover:bg-red-900/30 hover:text-red-500 shadow-sm`}
                >
                    <Heart size={14} />
                </button>

                {/* Product image */}
                <div className="relative pt-12 sm:pt-16 pb-2 sm:pb-3 overflow-hidden flex-shrink-0">
                    <ProductImage
                        product={product}
                        className="w-full h-24 sm:h-28 md:h-32 object-contain transition-all duration-500 group-hover:scale-110"
                        placeholderClassName="w-full h-24 sm:h-28 md:h-32"
                    />
                </div>

                {/* Rating */}
                <StarRating rating={rating} />

                {/* Product name */}
                <h3 className="text-xs sm:text-sm leading-4 sm:leading-5 line-clamp-2 min-h-[32px] sm:min-h-[40px] text-gray-800 dark:text-gray-200 group-hover:text-[#002874] dark:group-hover:text-[#4C6FB6] transition-colors font-medium">
                    {product.name}
                </h3>

                {/* Price and cart */}
                <div className="mt-auto pt-2 sm:pt-3 flex items-end justify-between gap-1 sm:gap-2">
                    <div className="flex-1 min-w-0">
                        {oldPriceElement && (
                            <span className="text-[9px] sm:text-[11px] text-gray-400 dark:text-gray-500 line-through block mb-0.5">
                                {formattedOldPrice}
                            </span>
                        )}

                        <span className="font-bold text-xs sm:text-sm text-gray-900 dark:text-gray-100 truncate block">
                            {price}
                            <span className="text-[8px] sm:text-[10px] ms-0.5 font-normal text-gray-500">
                                {' '}تومان
                            </span>
                        </span>
                    </div>

                    <button
                        type="button"
                        onClick={handleAddToCart}
                        aria-label={`افزودن ${product.name} به سبد خرید`}
                        className={`flex-shrink-0 p-1.5 sm:p-2 rounded-lg sm:rounded-xl transition-all duration-300 ${
                            isHovered
                                ? 'opacity-100 scale-100 bg-[#002874] text-white hover:bg-[#001d5a]'
                                : 'opacity-0 scale-90 bg-gray-100 dark:bg-gray-800 text-gray-400'
                        }`}
                    >
                        <ShoppingBag size={14} />
                    </button>
                </div>
            </div>
        </div>
    );
};

export default CategoryProductCard;
