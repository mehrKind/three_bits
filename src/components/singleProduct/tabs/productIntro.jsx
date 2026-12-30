// src/components/singleProduct/tabs/productIntro.jsx
import React from 'react';

const productIntro = ({ product }) => {
    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-extrabold text-gray-900 dark:text-white relative pb-3 before:absolute before:bottom-0 before:right-0 before:h-1 before:w-24 before:bg-[#002874] dark:before:bg-[#4C6FB6] before:rounded">
                معرفی محصول
            </h2>

            <div className="text-gray-700 dark:text-gray-300 leading-8 text-justify space-y-4">
                <p>{product?.short_description || 'توضیحاتی برای این محصول ثبت نشده است.'}</p>
            </div>
        </div>
    );
};

export default productIntro;