import { productFeatures } from '../../utils/helpers/productFeatures';
// src/components/singleProduct/productMainInfo.jsx
import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Star, ChevronLeft, ChevronDown, Award } from 'react-feather';

const ProductMainInfo = ({ product }) => {
    const [showAllFeatures, setShowAllFeatures] = useState(false);
    const [selectedColor, setSelectedColor] = useState(product?.colors?.[0] || null); // اضافه شد

    const features = productFeatures(product);
    const visibleFeatures = showAllFeatures ? features : features.slice(0, 4);

    return (
        <div className="space-y-5">
            {/* دسته‌بندی و برند */}
            <div className="flex items-center gap-2 text-xs text-gray-500 dark:text-gray-400">
                <Link to={`/category/${(product?.category ?? product?.categoryId)}`} className="text-[#002874]  dark:text-[#4C6FB6] hover:underline font-medium">{product?.category_name || 'دسته‌بندی'}</Link>
                <span>/</span>
                {(product?.brand_name || product?.brandId) && <span className="bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded-lg">{product.brand_name || `برند ${product.brandId}`}</span>}
            </div>

            {/* عنوان */}
            <div>
                <h1 className="text-xl lg:text-2xl font-extrabold text-gray-900 dark:text-white leading-9">
                    {product?.name}
                </h1>
                {(product?.short_description || product?.shortDescription) && (
                    <p className="text-sm text-gray-400 dark:text-gray-500 mt-2 leading-6">{product.short_description || product.shortDescription}</p>
                )}
            </div>

            {/* امتیاز */}
            <div className="flex items-center gap-4 flex-wrap">
                <div className="flex items-center gap-1.5 bg-gray-100 dark:bg-gray-800 rounded-xl px-3 py-1.5">
                    <Star size={16} className="text-amber-400 fill-amber-400" />
                    <span className="text-sm font-bold text-gray-800 dark:text-white">{product?.rating || 0}</span>
                    <span className="text-xs text-gray-500">از ۵</span>
                </div>
                <span className="text-xs text-gray-500">({Math.floor((product?.rating || 0) * 25)} دیدگاه)</span>
                <Link to="#reviews" className="text-xs text-[#002874]  dark:text-[#4C6FB6] hover:underline flex items-center gap-1">
                    مشاهده نظرات <ChevronLeft size={12} />
                </Link>
            </div>

            {/* انتخاب رنگ */}
            {product?.colors?.length > 0 && (
                <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl p-4">
                    <div className="flex items-center justify-between mb-3">
                        <p className="text-sm font-bold text-gray-700 dark:text-gray-300">انتخاب رنگ:</p>
                        <span className="text-xs text-gray-500 bg-white dark:bg-gray-800 px-2 py-1 rounded-lg">
              {product.colors.length} رنگ
            </span>
                    </div>
                    <div className="flex items-center gap-3 flex-wrap">
                        {product.colors.map((color, idx) => (
                            <button
                                key={idx}
                                onClick={() => setSelectedColor(color)}
                                className={`group flex items-center gap-2 px-3 py-2 rounded-xl border-2 transition-all ${
                                    selectedColor === color
                                        ? 'border-[#002874] dark:border-[#4C6FB6] bg-[#002874]/5 dark:bg-[#4C6FB6]/10'
                                        : 'border-gray-200 dark:border-gray-700 hover:border-gray-400'
                                }`}
                            >
                                <span
                                    className="w-5 h-5 rounded-full border-2 border-white shadow-md"
                                    style={{ backgroundColor: color.toLowerCase() === 'مشکی' ? '#1a1a1a' :
                                            color.toLowerCase() === 'سفید' ? '#ffffff' :
                                                color.toLowerCase() === 'قرمز' ? '#ef4444' :
                                                    color.toLowerCase() === 'آبی' ? '#3b82f6' :
                                                        color.toLowerCase() === 'سبز' ? '#22c55e' :
                                                            color.toLowerCase() === 'زرد' ? '#eab308' : color }}
                                ></span>
                                <span className="text-xs text-gray-600 dark:text-gray-400 group-hover:text-gray-800 dark:group-hover:text-gray-200">
                  {color}
                </span>
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {/* ویژگی‌های ثبت‌شدهٔ محصول */}
            <div className="bg-gray-50 dark:bg-gray-900/50 rounded-2xl p-4">
                <div className="flex items-center justify-between mb-3">
                    <p className="text-sm font-bold text-gray-700 dark:text-gray-300 flex items-center gap-2">
                        <Award size={16} className="text-[#002874]  dark:text-[#4C6FB6]" />
                        ویژگی‌های کلیدی
                    </p>
                    {features.length > 4 && <button
                        type="button"
                        aria-expanded={showAllFeatures}
                        onClick={() => setShowAllFeatures(!showAllFeatures)}
                        className="text-xs text-[#002874]  dark:text-[#4C6FB6] hover:underline flex items-center gap-1"
                    >
                        {showAllFeatures ? 'بستن' : 'نمایش همه'}
                        <ChevronDown size={12} className={`transition-transform ${showAllFeatures ? 'rotate-180' : ''}`} />
                    </button>}
                </div>

                <dl className="divide-y divide-gray-200 dark:divide-gray-800">
                    {visibleFeatures.map((feature) => (
                        <div
                            key={feature.id}
                            className="flex items-start justify-between gap-4 py-3"
                        >
                            <dt className="text-sm text-gray-500 dark:text-gray-400">{feature.name}</dt>

                            <dd className="text-sm font-medium text-gray-900 dark:text-white text-left break-words">{feature.value}</dd>
                        </div>
                    ))}
                </dl>

                {features.length === 0 && (
                    <p className="text-xs text-gray-500 text-center py-4">
                        ویژگی‌ای برای این محصول ثبت نشده است.
                    </p>
                )}
            </div>

        </div>
    );
};

export default ProductMainInfo;