import {it} from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFile} from 'node:fs/promises';
const context = vm.createContext({URLSearchParams});
const source = new vm.SourceTextModule(await readFile(new URL('../src/utils/helpers/productFilters.js', import.meta.url), 'utf8'), {context});
await source.link(() => {}); await source.evaluate();
const {readProductFilters, productApiParams, productFilterParams, priceFilterError, normalizePriceInput} = source.namespace;
it('sends every applied filter to the API instead of filtering a single page', () => {
    const filters = readProductFilters(new URLSearchParams('q=router&categories=1,2&brands=3,4&minPrice=0&maxPrice=5000000&available=true&discounted=true&sort=cheapest&page=2'));
    const api = productApiParams(filters);
    assert.equal(api.search, 'router'); assert.equal(api.categories, '1,2'); assert.equal(api.brands, '3,4');
    assert.equal(api.min_price, '0'); assert.equal(api.max_price, '5000000');
    assert.equal(api.in_stock, 'true'); assert.equal(api.discounted, 'true'); assert.equal(api.ordering, 'price'); assert.equal(api.page, 2);
});
it('retains search and selections while applying filters resets pagination', () => {
    const original = readProductFilters(new URLSearchParams('q=router&categories=2&sort=expensive&page=5'));
    const params = productFilterParams(original);
    assert.equal(params.get('q'), 'router'); assert.equal(params.get('categories'), '2'); assert.equal(params.get('sort'), 'expensive');
    assert.equal(readProductFilters(params).page, 1);
});
it('reads old links and real API parameter aliases', () => {
    const filters = readProductFilters(new URLSearchParams('search=USB&category=2&brand=4&min_price=100&ordering=-discount&amazing=true'));
    const api = productApiParams(filters);
    assert.equal(api.search, 'USB'); assert.equal(api.categories, '2'); assert.equal(api.brands, '4');
    assert.equal(api.min_price, '100'); assert.equal(api.ordering, '-discount'); assert.equal(api.discounted, 'true');
});
it('normalizes Persian prices and catches invalid ranges', () => {
    assert.equal(normalizePriceInput('۱٬۲۵۰٬۰۰۰'), '1250000');
    assert.equal(normalizePriceInput('١,٢٥٠'), '1250');
    assert.equal(priceFilterError({minPrice: '0', maxPrice: '100'}), '');
    for (const [minPrice,maxPrice] of [['500','100'], ['-1',''], ['NaN',''], ['', 'Infinity']]) assert.notEqual(priceFilterError({minPrice,maxPrice}), '');
});
it('normalizes invalid pages and unsupported sorts', () => {
    for (const page of ['0','-1','NaN','1.5','99999999999999999999']) assert.equal(readProductFilters(new URLSearchParams({page})).page, 1);
    assert.equal(readProductFilters(new URLSearchParams('sort=popular')).sort,'newest');
});
