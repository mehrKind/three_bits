
import React, { useEffect, useState } from "react";
import Skeleton from "react-loading-skeleton";
import "react-loading-skeleton/dist/skeleton.css";

import {
    Clock,
    Eye,
    ChevronLeft,
    X,
    Package,
    MapPin,
    CreditCard,
    Truck,
    RefreshCw,
} from "react-feather";

import { Link } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import { getMyOrders } from "../../../api/order";

// ==========================================
// وضعیت‌های سفارش
// ==========================================
const statusConfig = {
    pending: {
        label: "در انتظار پرداخت",
        color: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400",
    },
    processing: {
        label: "در حال پردازش",
        color: "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400",
    },
    shipped: {
        label: "ارسال شده",
        color: "bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400",
    },
    delivered: {
        label: "تحویل شده",
        color: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400",
    },
    cancelled: {
        label: "لغو شده",
        color: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400",
    },
};

const getStatus = (order) => {
    const fallback = {
        label: order.status || "نامشخص",
        color: "bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-300",
    };

    return {
        ...(statusConfig[order.status] || fallback),
        label: order.status_label || statusConfig[order.status]?.label || fallback.label,
    };
};

const formatPrice = (value) => {
    const amount = Number(value ?? 0);

    if (!Number.isFinite(amount)) return "۰";

    return amount.toLocaleString("fa-IR");
};

const formatDate = (value) => {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "—";

    return date.toLocaleDateString("fa-IR");
};

const formatDateTime = (value) => {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "—";

    return date.toLocaleString("fa-IR");
};

// ==========================================
// اسکلتون بارگذاری
// ==========================================
const OrdersSkeleton = () => (
    <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-5">
        <Skeleton
            width={140}
            height={20}
            className="dark:!bg-gray-800 mb-4"
        />

        {[...Array(4)].map((_, index) => (
            <div
                key={index}
                className="flex items-center justify-between gap-4 py-4 border-b border-gray-100 dark:border-gray-800 last:border-0"
            >
                <div className="flex-1">
                    <Skeleton
                        width={110}
                        height={14}
                        className="dark:!bg-gray-800 mb-2"
                    />
                    <Skeleton
                        width={160}
                        height={12}
                        className="dark:!bg-gray-800"
                    />
                </div>

                <Skeleton
                    width={85}
                    height={26}
                    borderRadius={9999}
                    className="dark:!bg-gray-800"
                />
            </div>
        ))}
    </div>
);

// ==========================================
// مودال جزئیات سفارش
// ==========================================
const OrderDetailModal = ({ order, onClose }) => {
    if (!order) return null;

    const status = getStatus(order);
    const items = order.items || [];

    return (
        <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
            onClick={onClose}
        >
            <motion.div
                initial={{ scale: 0.95, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.95, opacity: 0 }}
                transition={{ duration: 0.2 }}
                className="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto bg-white dark:bg-[#111] rounded-2xl shadow-2xl"
                onClick={(event) => event.stopPropagation()}
            >
                {/* سربرگ */}
                <div className="sticky top-0 z-10 flex items-center justify-between gap-3 p-5 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-[#111]">
                    <div>
                        <h3 className="text-lg font-bold text-gray-900 dark:text-white">
                            جزئیات سفارش
                        </h3>

                        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                            شماره سفارش: {order.id}
                        </p>
                    </div>

                    <button
                        type="button"
                        onClick={onClose}
                        aria-label="بستن جزئیات سفارش"
                        className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
                    >
                        <X size={20} className="text-gray-500 dark:text-gray-400" />
                    </button>
                </div>

                <div className="p-5 space-y-5">
                    {/* وضعیت و تاریخ */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <div className="p-4 rounded-xl bg-gray-50 dark:bg-gray-900/50">
                            <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">
                                وضعیت سفارش
                            </p>

                            <span
                                className={`inline-flex px-3 py-1.5 rounded-full text-sm font-medium ${status.color}`}
                            >
                                {status.label}
                            </span>
                        </div>

                        <div className="p-4 rounded-xl bg-gray-50 dark:bg-gray-900/50">
                            <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">
                                تاریخ ثبت
                            </p>

                            <p className="text-sm font-medium text-gray-900 dark:text-white">
                                {formatDateTime(order.created_at)}
                            </p>
                        </div>
                    </div>

                    {/* آدرس ارسال */}
                    <div className="p-4 rounded-xl border border-gray-200 dark:border-gray-800">
                        <h4 className="text-sm font-bold text-gray-900 dark:text-white mb-3 flex items-center gap-2">
                            <MapPin
                                size={16}
                                className="text-[#002874] dark:text-[#4C6FB6]"
                            />
                            آدرس ارسال
                        </h4>

                        <p className="text-sm leading-7 text-gray-700 dark:text-gray-300">
                            {order.address_text || "آدرسی ثبت نشده است."}
                        </p>

                        <div className="flex flex-wrap items-center gap-3 mt-2 text-xs text-gray-500 dark:text-gray-400">
                            {order.province && <span>{order.province}</span>}
                            {order.city && <span>{order.city}</span>}
                        </div>

                        {order.receiver_name && (
                            <p className="mt-3 text-sm text-gray-700 dark:text-gray-300">
                                تحویل‌گیرنده: {order.receiver_name}
                            </p>
                        )}

                        {order.receiver_phone && (
                            <p className="mt-1 text-sm text-gray-700 dark:text-gray-300">
                                تلفن: {order.receiver_phone}
                            </p>
                        )}

                        {order.postal_code && (
                            <p className="mt-1 text-sm text-gray-700 dark:text-gray-300">
                                کد پستی: {order.postal_code}
                            </p>
                        )}
                    </div>

                    {/* اقلام سفارش */}
                    <div className="p-4 rounded-xl border border-gray-200 dark:border-gray-800">
                        <h4 className="text-sm font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
                            <Package
                                size={16}
                                className="text-[#002874] dark:text-[#4C6FB6]"
                            />
                            اقلام سفارش ({formatPrice(items.length)} قلم)
                        </h4>

                        {items.length > 0 ? (
                            <div className="space-y-3">
                                {items.map((item) => (
                                    <div
                                        key={item.id ?? `${item.product_name}-${item.quantity}`}
                                        className="flex items-start justify-between gap-4 py-3 border-b border-gray-100 dark:border-gray-800 last:border-0"
                                    >
                                        <div className="min-w-0">
                                            <p className="text-sm font-medium text-gray-800 dark:text-gray-200">
                                                {item.product_name || "محصول"}
                                            </p>

                                            {item.product_model && (
                                                <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                                    مدل: {item.product_model}
                                                </p>
                                            )}

                                            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                                تعداد: {formatPrice(item.quantity)}
                                            </p>
                                        </div>

                                        <div className="shrink-0 text-left">
                                            <p className="text-sm font-medium text-gray-900 dark:text-white">
                                                {formatPrice(item.price)} تومان
                                            </p>

                                            {item.total_price != null && (
                                                <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                                    جمع: {formatPrice(item.total_price)} تومان
                                                </p>
                                            )}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        ) : (
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                                اطلاعات اقلام این سفارش موجود نیست.
                            </p>
                        )}
                    </div>

                    {/* جمع مبالغ */}
                    <div className="p-4 rounded-xl bg-gray-50 dark:bg-gray-900/50">
                        <h4 className="text-sm font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
                            <CreditCard
                                size={16}
                                className="text-[#002874] dark:text-[#4C6FB6]"
                            />
                            خلاصه مالی سفارش
                        </h4>

                        <div className="space-y-3">
                            <div className="flex items-center justify-between gap-4">
                                <span className="text-sm text-gray-500 dark:text-gray-400">
                                    مبلغ کالاها
                                </span>
                                <span className="text-sm text-gray-700 dark:text-gray-300">
                                    {formatPrice(order.subtotal)} تومان
                                </span>
                            </div>

                            <div className="flex items-center justify-between gap-4">
                                <span className="text-sm text-gray-500 dark:text-gray-400">
                                    تخفیف
                                </span>
                                <span className="text-sm text-gray-700 dark:text-gray-300">
                                    {formatPrice(order.discount)} تومان
                                </span>
                            </div>

                            <div className="flex items-center justify-between gap-4">
                                <span className="text-sm text-gray-500 dark:text-gray-400">
                                    هزینه ارسال
                                </span>
                                <span className="text-sm text-gray-700 dark:text-gray-300">
                                    {formatPrice(order.shipping_cost)} تومان
                                </span>
                            </div>

                            <div className="flex items-center justify-between gap-4 pt-3 border-t border-gray-200 dark:border-gray-700">
                                <span className="text-base font-bold text-gray-900 dark:text-white">
                                    جمع کل
                                </span>
                                <span className="text-lg font-bold text-[#002874] dark:text-[#4C6FB6]">
                                    {formatPrice(order.total_price)} تومان
                                </span>
                            </div>
                        </div>
                    </div>

                    {order.expires_at && order.status === "pending" && (
                        <p className="text-xs text-gray-500 dark:text-gray-400">
                            مهلت سفارش تا: {formatDateTime(order.expires_at)}
                        </p>
                    )}
                </div>

                {/* پایین مودال */}
                <div className="sticky bottom-0 p-5 border-t border-gray-200 dark:border-gray-800 bg-white dark:bg-[#111]">
                    <button
                        type="button"
                        onClick={onClose}
                        className="w-full py-2.5 rounded-xl bg-[#002874] text-white font-medium hover:bg-[#001d5a] transition"
                    >
                        بستن
                    </button>
                </div>
            </motion.div>
        </motion.div>
    );
};

// ==========================================
// کامپوننت آخرین سفارشات
// ==========================================
const DashboardRecentOrders = ({
    orders: externalOrders,
    isLoading: externalLoading,
    onRefresh,
}) => {
    const [orders, setOrders] = useState(externalOrders || []);
    const [isLoading, setIsLoading] = useState(
        externalLoading ?? !externalOrders
    );
    const [error, setError] = useState("");
    const [selectedOrder, setSelectedOrder] = useState(null);
    const [refreshing, setRefreshing] = useState(false);

    const hasExternalOrders = externalOrders !== undefined;

    const loadOrders = async (isRefresh = false) => {
        if (isRefresh) {
            setRefreshing(true);
        } else {
            setIsLoading(true);
        }

        setError("");


        try {
            const response = await getMyOrders();


            if (!response?.status) {
                throw new Error(
                    response?.message || "دریافت سفارش‌ها ناموفق بود."
                );
            }

            setOrders(Array.isArray(response.data) ? response.data : []);
        } catch (err) {
            setError(err.message || "خطا در دریافت سفارش‌ها.");

            if (!hasExternalOrders) {
                setOrders([]);
            }
        } finally {
            setIsLoading(false);
            setRefreshing(false);
        }
    };

    useEffect(() => {
        if (hasExternalOrders) {
            setOrders(externalOrders || []);
            setIsLoading(Boolean(externalLoading));
            return;
        }


        loadOrders();
        // دریافت اولیه سفارش‌ها
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [externalOrders, externalLoading]);

    const handleRefresh = async () => {
        if (onRefresh) {
            await onRefresh();
            return;
        }

        await loadOrders(true);
    };

    if (isLoading) {
        return <OrdersSkeleton />;
    }

    if (error && orders.length === 0) {
        return (
            <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-8 text-center">
                <p className="text-sm text-red-500 mb-4">{error}</p>

                <button
                    type="button"
                    onClick={() => loadOrders()}
                    className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-[#002874] text-white hover:bg-[#001d5a] transition"
                >
                    <RefreshCw size={15} />
                    تلاش دوباره
                </button>
            </div>
        );
    }

    if (!orders.length) {
        return (
            <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-8 text-center">
                <Package
                    size={32}
                    className="mx-auto mb-3 text-gray-400"
                />

                <p className="text-gray-500 dark:text-gray-400">
                    هنوز سفارشی ثبت نشده است.
                </p>

                <Link
                    to="/"
                    className="mt-4 inline-block text-sm text-[#002874] dark:text-[#4C6FB6] hover:underline"
                >
                    رفتن به فروشگاه
                </Link>
            </div>
        );
    }

    return (
        <>
            <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 overflow-hidden">
                {/* عنوان */}
                <div className="p-5 border-b border-gray-200 dark:border-gray-800 flex items-center justify-between gap-3">
                    <div className="flex items-center gap-2">
                        <div className="p-1.5 rounded-lg bg-blue-100 dark:bg-blue-900/30">
                            <Clock
                                size={16}
                                className="text-blue-600 dark:text-blue-400"
                            />
                        </div>

                        <h2 className="text-base font-bold text-gray-900 dark:text-white">
                            آخرین سفارشات
                        </h2>
                    </div>

                    <div className="flex items-center gap-3">
                        <button
                            type="button"
                            onClick={handleRefresh}
                            disabled={refreshing}
                            title="به‌روزرسانی سفارش‌ها"
                            className="p-1.5 rounded-lg text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 disabled:opacity-50"
                        >
                            <RefreshCw
                                size={15}
                                className={refreshing ? "animate-spin" : ""}
                            />
                        </button>

                        <Link
                            to="/user/orders"
                            className="text-xs text-[#002874] dark:text-[#4C6FB6] hover:underline flex items-center gap-0.5"
                        >
                            مشاهده همه
                            <ChevronLeft size={14} />
                        </Link>
                    </div>
                </div>

                {/* پیام خطای به‌روزرسانی */}
                {error && (
                    <p className="px-5 pt-3 text-sm text-red-500">
                        {error}
                    </p>
                )}

                {/* لیست */}
                <div className="divide-y divide-gray-100 dark:divide-gray-800">
                    {orders.slice(0, 5).map((order) => {
                        const status = getStatus(order);

                        return (
                            <div
                                key={order.id}
                                className="flex items-center justify-between gap-3 p-4 hover:bg-gray-50 dark:hover:bg-gray-900/50 transition"
                            >
                                <div className="min-w-0">
                                    <p className="text-sm font-medium text-[#002874] dark:text-[#4C6FB6]">
                                        سفارش #{order.id}
                                    </p>

                                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-2">
                                        <span className="text-xs text-gray-500 dark:text-gray-400">
                                            {formatDate(order.created_at)}
                                        </span>

                                        <span className="text-xs text-gray-700 dark:text-gray-300">
                                            {formatPrice(order.total_price)} تومان
                                        </span>
                                    </div>
                                </div>

                                <div className="flex items-center gap-2 shrink-0">
                                    <span
                                        className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium ${status.color}`}
                                    >
                                        {status.label}
                                    </span>

                                    <button
                                        type="button"
                                        onClick={() => setSelectedOrder(order)}
                                        aria-label={`مشاهده سفارش ${order.id}`}
                                        title="مشاهده جزئیات"
                                        className="p-2 rounded-lg text-gray-500 hover:text-[#002874] hover:bg-gray-100 dark:hover:bg-gray-800 transition"
                                    >
                                        <Eye size={16} />
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* مودال */}
            <AnimatePresence>
                {selectedOrder && (
                    <OrderDetailModal
                        key={selectedOrder.id}
                        order={selectedOrder}
                        onClose={() => setSelectedOrder(null)}
                    />
                )}
            </AnimatePresence>
        </>
    );
};

export default DashboardRecentOrders;
