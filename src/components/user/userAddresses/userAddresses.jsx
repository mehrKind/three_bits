import React, { useState, useEffect, useCallback } from 'react';
import { toast } from 'react-toastify';

import AddressCard from './addressCard';
import AddressFormModal from './addressFormModal';
import AddressDeleteModal from './addressDeleteModal';

import { getMyAddresses, createAddress, updateAddress, deleteAddress, setDefaultAddress } from '../../../api/address';

const MAX_ADDRESSES = 5;

const getErrorMessage = (error) => {
    const data = error?.response?.data;

    if (data?.detail) return data.detail;
    if (data?.message) return data.message;

    if (data && typeof data === 'object') {
        const messages = Object.entries(data).flatMap(([field, errors]) => {
            const items = Array.isArray(errors) ? errors : [errors];

            return items
                .filter(item => typeof item === 'string')
                .map(item => `${field}: ${item}`);
        });

        if (messages.length) return messages.join('\n');
    }

    return 'خطایی رخ داد. لطفاً دوباره تلاش کنید.';
};

const UserAddresses = () => {
    const [addresses, setAddresses] = useState([]);
    const [isLoading, setIsLoading] = useState(true);
    const [isSaving, setIsSaving] = useState(false);
    const [deletingId, setDeletingId] = useState(null);
    const [defaultChangingId, setDefaultChangingId] = useState(null);

    const [formModal, setFormModal] = useState({
        isOpen: false,
        address: null,
    });

    const [deleteModal, setDeleteModal] = useState({
        isOpen: false,
        address: null,
    });

    const loadAddresses = useCallback(async () => {
        setIsLoading(true);

        try {
            const data = await getMyAddresses();
            setAddresses(data);
        } catch (error) {
            toast.error(getErrorMessage(error));
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        loadAddresses();
    }, [loadAddresses]);

    const handleAdd = () => {
        if (addresses.length >= MAX_ADDRESSES) {
            toast.error(`حداکثر ${MAX_ADDRESSES} آدرس می‌توانید ثبت کنید`);
            return;
        }

        setFormModal({
            isOpen: true,
            address: null,
        });
    };

    const handleEdit = (address) => {
        setFormModal({
            isOpen: true,
            address,
        });
    };

    const handleDelete = (address) => {
        setDeleteModal({
            isOpen: true,
            address,
        });
    };

    const closeFormModal = () => {
        if (isSaving) return;

        setFormModal({
            isOpen: false,
            address: null,
        });
    };

    const closeDeleteModal = () => {
        if (deletingId !== null) return;

        setDeleteModal({
            isOpen: false,
            address: null,
        });
    };

    // افزودن یا ویرایش آدرس
    const handleSave = async (formData) => {
        if (isSaving) return;

        setIsSaving(true);

        try {
            if (formData.id) {
                await updateAddress(formData.id, formData);
                toast.success('آدرس با موفقیت ویرایش شد');
            } else {
                await createAddress(formData);
                toast.success('آدرس جدید با موفقیت اضافه شد');
            }

            setFormModal({
                isOpen: false,
                address: null,
            });

            await loadAddresses();
        } catch (error) {
            toast.error(getErrorMessage(error));
        } finally {
            setIsSaving(false);
        }
    };

    // حذف آدرس
    const handleConfirmDelete = async () => {
        const addressId = deleteModal.address?.id;

        if (!addressId || deletingId !== null) return;

        setDeletingId(addressId);

        try {
            await deleteAddress(addressId);

            toast.success('آدرس با موفقیت حذف شد');

            setDeleteModal({
                isOpen: false,
                address: null,
            });

            await loadAddresses();
        } catch (error) {
            toast.error(getErrorMessage(error));
        } finally {
            setDeletingId(null);
        }
    };

    // تغییر آدرس پیش‌فرض
    const handleSetDefault = async (addressId) => {

        if (defaultChangingId !== null) return;

        setDefaultChangingId(addressId);

        try {
            const rsep= await setDefaultAddress(addressId);
            console.log(rsep.data);

            toast.success('آدرس پیش‌فرض تغییر کرد');

            await loadAddresses();
        } catch (error) {
            toast.error(getErrorMessage(error));
        } finally {
            setDefaultChangingId(null);
        }
    };

    return (
        <div className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
                <h1 className="text-xl lg:text-2xl font-bold text-gray-900 dark:text-white">
                    آدرس‌های من
                </h1>

                <button
                    onClick={handleAdd}
                    disabled={addresses.length >= MAX_ADDRESSES || isLoading}
                    className="flex items-center gap-2 px-4 py-2.5 bg-[#002874] text-white rounded-xl text-sm font-medium hover:bg-[#001d5a] transition disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    + افزودن آدرس جدید
                </button>
            </div>

            {isLoading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {[...Array(2)].map((_, i) => (
                        <div
                            key={i}
                            className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-5 animate-pulse"
                        >
                            <div className="h-4 w-24 bg-gray-200 dark:bg-gray-800 rounded mb-3" />
                            <div className="h-3 w-full bg-gray-200 dark:bg-gray-800 rounded mb-2" />
                            <div className="h-3 w-3/4 bg-gray-200 dark:bg-gray-800 rounded mb-2" />
                            <div className="h-3 w-1/2 bg-gray-200 dark:bg-gray-800 rounded" />
                        </div>
                    ))}
                </div>
            ) : addresses.length === 0 ? (
                <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-12 text-center">
                    <p className="text-gray-500 dark:text-gray-400 mb-4">
                        هنوز آدرسی ثبت نکرده‌اید
                    </p>

                    <button
                        onClick={handleAdd}
                        className="px-6 py-2.5 bg-[#002874] dark:bg-[#4C6FB6] text-white rounded-xl text-sm font-medium"
                    >
                        ثبت آدرس جدید
                    </button>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {addresses.map((address) => (
                        <AddressCard
                            key={address.id}
                            address={address}
                            onEdit={() => handleEdit(address)}
                            onDelete={() => handleDelete(address)}
                            onSetDefault={() => handleSetDefault(address.id)}
                        />
                    ))}
                </div>
            )}

            <AddressFormModal
                isOpen={formModal.isOpen}
                address={formModal.address}
                onClose={closeFormModal}
                onSave={handleSave}
                isSaving={isSaving}
            />

            <AddressDeleteModal
                isOpen={deleteModal.isOpen}
                address={deleteModal.address}
                onClose={closeDeleteModal}
                onConfirm={handleConfirmDelete}
                isDeleting={deletingId !== null}
            />
        </div>
    );
};

export default UserAddresses;