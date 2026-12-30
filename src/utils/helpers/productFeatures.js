export function productFeatures(product) {
    return (product?.attribute_values || [])
        .filter(item => item.attribute_name?.trim() && item.value !== null && item.value !== undefined && String(item.value).trim() !== '')
        .map(item => {
            let value = String(item.value).trim();
            if (item.attribute_type === 'boolean') {
                if (['true', '1', 'yes'].includes(value.toLowerCase())) value = 'بله';
                else if (['false', '0', 'no'].includes(value.toLowerCase())) value = 'خیر';
            }
            return {id: item.id ?? item.attribute, name: item.attribute_name, value};
        });
}
