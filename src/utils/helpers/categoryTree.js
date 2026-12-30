
export const buildCategoryTree = (categories = []) => {
    if (!Array.isArray(categories)) return [];

    const categoryMap = new Map(
        categories.map((category) => [
            String(category.id),
            {
                ...category,
                subcategories: [],
            },
        ])
    );

    const roots = [];

    categories.forEach((category) => {
        const current = categoryMap.get(String(category.id));

        if (category.parent_id != null) {
            const parent = categoryMap.get(String(category.parent_id));

            if (parent) {
                parent.subcategories.push(current);
            } else {
                roots.push(current);
            }
        } else {
            roots.push(current);
        }
    });

    return roots;
};