import React, { useState, useEffect, useCallback } from 'react';
import { toast } from 'react-toastify';
import WalletBalanceCard from './walletBalanceCard';
import WalletTransactions from './walletTransactions';

import { getMyWallet, getWalletTransactions } from '../../../api/wallet';
// import { getErrorMessage } from '../../../utils/getErrorMessage';

const mapTransaction = (t) => {
    const createdAt = new Date(t.created_at);

    return {
        id: t.id,
        type: t.transaction_type === 'credit' ? 'deposit' : 'withdrawal',
        amount: Number(t.amount),
        status: t.status === 'success' ? 'successful' : t.status,
        date: createdAt.toLocaleDateString('fa-IR'),
        time: createdAt.toLocaleTimeString('fa-IR', { hour: '2-digit', minute: '2-digit' }),
        trackingCode: t.reference_id || `TRX-${t.id}`,
        description: t.description,
    };
};

const UserWallet = () => {
    const [balance, setBalance] = useState(0);
    const [transactions, setTransactions] = useState([]);
    const [isLoading, setIsLoading] = useState(true);

    const loadWallet = useCallback(async () => {
        try {
            const [wallet, list] = await Promise.all([
                getMyWallet(),
                getWalletTransactions(),
            ]);

            setBalance(Number(wallet.balance));
            setTransactions(list.map(mapTransaction));
        } catch (error) {
            toast.error(error.message || 'دریافت اطلاعات کیف پول ناموفق بود.');
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        loadWallet();
    }, [loadWallet]);

    return (
        <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                    <h1 className="text-xl lg:text-2xl font-bold text-gray-900 dark:text-white">کیف پول</h1>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">مدیریت اعتبار و تراکنش‌ها</p>
                </div>
            </div>

            <WalletBalanceCard
                balance={balance}
                isLoading={isLoading}
                onWithdraw={() => toast.info('قابلیت برداشت به‌زودی فعال می‌شود')}
            />

            <WalletTransactions transactions={transactions} isLoading={isLoading} />


        </div>
    );
};

export default UserWallet;