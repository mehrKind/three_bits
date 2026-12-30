import { useRef } from 'react';
import { toast } from 'react-toastify';
import { getImageUrl } from '../../../utils/helpers/imageUrl';
const ProfileAvatarUpload = ({avatar, userName, isLoading, isSaving, onAvatarChange}) => {
    const input = useRef(null);
    const select = async event => {
        const file = event.target.files?.[0];
        event.target.value = '';
        if (!file) return;
        if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) return toast.error('فرمت مجاز: JPG، PNG یا WebP');
        if (file.size > 2 * 1024 * 1024) return toast.error('حداکثر حجم تصویر ۲ مگابایت است.');
        await onAvatarChange(file);
    };
    return <div className="flex items-center gap-5 bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800 p-6">
        {avatar ? <img src={getImageUrl(avatar)} alt="تصویر پروفایل" className="w-20 h-20 rounded-2xl object-cover" /> : <div aria-label="بدون تصویر پروفایل" className="w-20 h-20 rounded-2xl bg-blue-100 flex items-center justify-center text-3xl text-blue-800">{userName?.[0] || '؟'}</div>}
        <div><h2 className="font-bold dark:text-white">{isLoading ? 'در حال دریافت اطلاعات…' : userName || 'کاربر'}</h2>
            <div className="flex gap-3 mt-3">
                <button disabled={isLoading || isSaving} onClick={() => input.current.click()} className="bg-[#002874] text-white rounded-lg px-3 py-2 text-sm disabled:opacity-50">{isSaving ? 'در حال ذخیره…' : 'تغییر تصویر'}</button>
                {avatar && <button disabled={isSaving} onClick={() => onAvatarChange(null)} className="text-red-600 text-sm">حذف تصویر</button>}
            </div><p className="text-xs text-gray-500 mt-2">JPG، PNG یا WebP؛ حداکثر ۲ مگابایت</p>
        </div><input ref={input} aria-label="انتخاب تصویر پروفایل" type="file" accept="image/jpeg,image/png,image/webp" className="hidden" onChange={select} />
    </div>;
};
export default ProfileAvatarUpload;
