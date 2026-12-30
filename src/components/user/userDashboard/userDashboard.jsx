
import React, { useState, useEffect, useMemo } from "react";

import DashboardSummaryCards from "./dashboardSummaryCards";
import DashboardRecentOrders from "./dashboardRecentOrders";
import DashboardRecommendedProducts from "./dashboardRecommendedProducts";

import { getProducts } from "../../../api/productsApi";
import { getMyWallet } from "../../../api/wallet";
import { getMyAddresses } from "../../../api/address";
import { getImageUrl } from "../../../utils/helpers/imageUrl";
import { getMyOrders } from "../../../api/order";

const UserDashboard = () => {
    const [walletBalance, setWalletBalance] = useState(0);
    const [addressCount, setAddressCount] = useState(0);
    const [orders, setOrders] = useState([]);
    const [products, setProducts] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [ordersError, setOrdersError] = useState("");

    useEffect(() => {
        let isMounted = true;

        const loadData = async () => {
            setIsLoading(true);
            setOrdersError("");

            try {
                // دریافت سفارش‌های واقعی کاربر از بک‌اند
                const response = await getMyOrders();

                if (!response?.status) {
                    throw new Error(
                        response?.message || "دریافت سفارش‌ها ناموفق بود."
                    );
                }

                const userOrders = Array.isArray(response.data)
                    ? response.data
                    : [];

                const [wallet, addresses, catalog] = await Promise.all([
                    getMyWallet(), getMyAddresses(), getProducts({page_size: 3}),
                ]);
                const recommended = (catalog.data || []).map(product => ({
                    ...product, image: getImageUrl(product.images?.find(image => image.is_primary)?.image || product.images?.[0]?.image),
                    price: Number(product.price).toLocaleString('fa-IR'),
                }));
                if (isMounted) {
                    setWalletBalance(Number(wallet.balance));
                    setAddressCount(addresses.length);
                }

                if (isMounted) {
                    setOrders(userOrders);
                    setProducts(recommended);
                }
            } catch (error) {
                console.error("خطا در دریافت اطلاعات داشبورد:", error);

                if (isMounted) {
                    setOrders([]);
                    setOrdersError(
                        error.message || "دریافت سفارش‌ها ناموفق بود."
                    );

                    setProducts([]);
                }
            } finally {
                if (isMounted) {
                    setIsLoading(false);
                }
            }
        };

        loadData();

        return () => {
            isMounted = false;
        };
    }, []);

    // محاسبه آمار بر اساس سفارش‌های واقعی کاربر
    const summary = useMemo(() => {
        const activeStatuses = ["pending", "paid", "processing", "shipped"];

        return {
            activeOrders: orders.filter((order) =>
                activeStatuses.includes(order.status)
            ).length,

            deliveredOrders: orders.filter(
                (order) => order.status === "delivered"
            ).length,

            walletBalance,
            addressCount,
        };
    }, [orders, walletBalance, addressCount]);

    return (
        <div className="space-y-5 lg:space-y-6">
            {/* سربرگ داشبورد */}
            <div className="flex items-center justify-between gap-3">
                <h1 className="text-xl lg:text-2xl font-bold text-gray-900 dark:text-white">
                    پیشخوان کاربری
                </h1>

                <p className="text-xs lg:text-sm text-gray-500 dark:text-gray-400 text-left">
                    {new Date().toLocaleDateString("fa-IR", {
                        weekday: "long",
                        year: "numeric",
                        month: "long",
                        day: "numeric",
                    })}
                </p>
            </div>

            {/* کارت‌های آماری */}
            <DashboardSummaryCards
                summary={summary}
                isLoading={isLoading}
            />

            {/* خطای دریافت سفارش‌ها */}
            {ordersError && (
                <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900/50 dark:bg-red-900/20 dark:text-red-300">
                    <p>{ordersError}</p>

                    <button
                        type="button"
                        onClick={() => window.location.reload()}
                        className="mt-2 font-medium underline"
                    >
                        تلاش دوباره
                    </button>
                </div>
            )}

            {/* آخرین سفارش‌ها و محصولات پیشنهادی */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                <div className="lg:col-span-2">
                    <DashboardRecentOrders
                        orders={orders}
                        isLoading={isLoading}
                    />
                </div>

                <div className="lg:col-span-1">
                    <DashboardRecommendedProducts
                        products={products}
                        isLoading={isLoading}
                    />
                </div>
            </div>
        </div>
    );
};

export default UserDashboard;
