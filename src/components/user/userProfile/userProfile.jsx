import { useEffect, useState } from 'react';
import { toast } from 'react-toastify';
import { getMe, updateMe, changePassword } from '../../../api/auth';
import ProfileInfoForm from './profileInfoForm';
import ProfileAvatarUpload from './profileAvatarUpload';
import ProfilePasswordChange from './profilePasswordChange';
import ProfileNotificationsSettings from './profileNotificationsSettings';

const tabs = [{id: 'info', label: 'اطلاعات شخصی'}, {id: 'password', label: 'رمز عبور'}, {id: 'notifications', label: 'تنظیمات اعلان‌ها'}];
const UserProfile = () => {
    const [activeTab, setActiveTab] = useState('info');
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState('');
    const [attempt, setAttempt] = useState(0);
    useEffect(() => {
        let active = true;
        setLoading(true);
        getMe().then(response => { if (active) { setUser(response.data); setError(''); } })
            .catch(err => { if (active) setError(err.message); })
            .finally(() => { if (active) setLoading(false); });
        return () => { active = false; };
    }, [attempt]);
    const save = async payload => {
        setSaving(true);
        try {
            const response = await updateMe(payload);
            setUser(response.data);
            window.dispatchEvent(new CustomEvent('profile-updated', { detail: response.data }));
            toast.success('تغییرات ذخیره شد.');
            return true;
        } catch (err) { toast.error(err.message); return false; }
        finally { setSaving(false); }
    };
    const savePassword = async data => {
        setSaving(true);
        try {
            await changePassword({ current_password: data.currentPassword, new_password: data.newPassword });
            setUser(previous => ({ ...previous, has_password: true }));
            toast.success('رمز عبور ذخیره شد.');
            return true;
        } catch (err) { toast.error(err.message); return false; }
        finally { setSaving(false); }
    };
    if (error) return <div role="alert" className="p-5 text-red-600">{error}<button className="block mt-3 underline" onClick={() => setAttempt(x => x + 1)}>تلاش دوباره</button></div>;
    const formUser = user && { ...user, firstName: user.first_name, lastName: user.last_name, birthDate: user.birth_date, nationalCode: user.national_code };
    return <div className="space-y-5">
        <h1 className="text-xl font-bold dark:text-white">پروفایل کاربری</h1>
        <ProfileAvatarUpload avatar={user?.avatar} userName={[user?.first_name, user?.last_name].filter(Boolean).join(' ')} isLoading={loading} isSaving={saving} onAvatarChange={file => {
            if (!file) return save({avatar: null});
            const payload = new FormData(); payload.append('avatar', file); return save(payload);
        }} />
        <div className="bg-white dark:bg-[#111] rounded-2xl border border-gray-200 dark:border-gray-800">
            <div className="flex border-b overflow-x-auto">{tabs.map(tab => <button key={tab.id} disabled={saving} onClick={() => setActiveTab(tab.id)} className={`px-5 py-3 text-sm whitespace-nowrap ${activeTab === tab.id ? 'border-b-2 border-blue-700 text-blue-700' : 'text-gray-500'}`}>{tab.label}</button>)}</div>
            <div className="p-5">
                {activeTab === 'info' && <ProfileInfoForm user={formUser} isLoading={loading} isSaving={saving} onSave={data => save({first_name: data.firstName, last_name: data.lastName, email: data.email || null, birth_date: data.birthDate || null, national_code: data.nationalCode || ''})} />}
                {activeTab === 'password' && !loading && <ProfilePasswordChange hasPassword={user?.has_password} isSaving={saving} onSave={savePassword} />}
                {activeTab === 'notifications' && !loading && <ProfileNotificationsSettings user={user} isLoading={loading} isSaving={saving} onSave={settings => save({notification_settings: settings})} />}
            </div>
        </div>
    </div>;
};
export default UserProfile;
