import { productFeatures } from '../../../utils/helpers/productFeatures';

export default function ProductSpecs({product}) {
    const general = [
        {name: 'دسته‌بندی', value: product?.category_name},
        {name: 'برند', value: product?.brand_name},
        {name: 'مدل', value: product?.model},
        {name: 'کد محصول', value: product?.sku},
    ].filter(item => item.value);
    const features = productFeatures(product);
    const groups = [{title: 'مشخصات کلی', items: general}, {title: 'ویژگی‌های فنی', items: features}];
    return <section className="space-y-6">
        <h2 className="text-xl font-bold text-gray-900 dark:text-white">مشخصات فنی</h2>
        {groups.filter(group => group.items.length).map(group => <div key={group.title}>
            <h3 className="font-semibold text-gray-800 dark:text-gray-200 mb-3">{group.title}</h3>
            <dl className="divide-y divide-gray-200 dark:divide-gray-800">{group.items.map(item => <div key={item.id ?? item.name} className="grid grid-cols-[minmax(100px,1fr)_2fr] gap-4 py-3 text-sm">
                <dt className="text-gray-500 dark:text-gray-400">{item.name}</dt><dd className="text-gray-900 dark:text-gray-100 break-words">{item.value}</dd>
            </div>)}</dl>
        </div>)}
        {!features.length && <p className="text-sm text-gray-500">ویژگی فنی برای این محصول ثبت نشده است.</p>}
    </section>;
}
