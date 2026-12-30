import { beforeEach, describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
import {create} from 'zustand';
import {randomUUID} from 'node:crypto';

let api, values, store, checkout, clearCheckout;
const deferred = () => {let resolve; const promise = new Promise(done => {resolve = done;}); return {promise, resolve};};
beforeEach(async () => {
    values = new Map([['access_token', 'access']]);
    const storage = {getItem: key => values.get(key) || null, setItem: (key,value) => values.set(key,value), removeItem: key => values.delete(key)};
    const context = vm.createContext({localStorage: storage, sessionStorage: storage, crypto: {randomUUID}});
    const defaults = {data: {items: [], total_items: 0}};
    api = {getCart: async () => defaults, addToCart: async () => defaults, updateCartItem: async () => defaults, removeCartItem: async () => defaults, clearCart: async () => defaults};
    const apiModule = new vm.SyntheticModule(Object.keys(api), function () {for (const key of Object.keys(api)) this.setExport(key, (...args) => api[key](...args));}, {context});
    const zustandModule = new vm.SyntheticModule(['create'], function () {this.setExport('create',create);}, {context});
    const tokens = new vm.SourceTextModule(await readFile(new URL('../src/utils/helpers/tokenStorage.js', import.meta.url),'utf8'),{context});
    const source = new vm.SourceTextModule(await readFile(new URL('../src/store/cart.js', import.meta.url),'utf8'),{context});
    await source.link(name => name === 'zustand' ? zustandModule : name.includes('cartAPI') ? apiModule : tokens);
    await source.evaluate();
    store = source.namespace.useCart;
    const requests = new vm.SourceTextModule(await readFile(new URL('../src/utils/helpers/checkoutRequest.js', import.meta.url),'utf8'),{context});
    await requests.link(() => {}); await requests.evaluate();
    checkout = requests.namespace.checkoutRequest; clearCheckout = requests.namespace.clearCheckoutRequest;
});

describe('cart and checkout state', () => {
    it('serializes cart mutations and uses confirmed server values', async () => {
        const gate = deferred(); const calls = [];
        api.updateCartItem = async (id, quantity) => {calls.push(['update',id,quantity]); await gate.promise; return {data: {total_items: 2}};};
        api.removeCartItem = async id => {calls.push(['remove',id]); return {data: {total_items: 0}};};
        const update = store.getState().update(10,2);
        const remove = store.getState().remove(10);
        await new Promise(resolve => setImmediate(resolve));
        assert.equal(calls.length,1);
        assert.equal(store.getState().pending,2);
        gate.resolve(); await Promise.all([update,remove]);
        assert.equal(calls.length,2);
        assert.equal(store.getState().cart.total_items,0);
        assert.equal(store.getState().pending,0);
    });
    it('does not overwrite newer cart changes with a stale load', async () => {
        const gate = deferred();
        api.getCart = () => gate.promise;
        const refresh = store.getState().refresh();
        api.addToCart = async () => ({data: {total_items: 1}});
        await store.getState().add(5);
        gate.resolve({data: {total_items: 0}}); await refresh;
        assert.equal(store.getState().cart.total_items,1);
    });
    it('does not restore an old cart after logout', async () => {
        const gate = deferred();
        api.addToCart = () => gate.promise;
        const adding = store.getState().add(5);
        await new Promise(resolve => setImmediate(resolve));
        values.delete('access_token'); store.getState().reset();
        values.set('access_token','another-user');
        gate.resolve({data: {total_items: 1}}); await adding;
        assert.equal(store.getState().cart,null);
    });
    it('retains the confirmed cart when a mutation fails', async () => {
        api.getCart = async () => ({data: {total_items: 2}});
        await store.getState().refresh();
        api.updateCartItem = async () => {throw new Error('Stock changed');};
        await assert.rejects(store.getState().update(5,3), /Stock changed/);
        assert.equal(store.getState().cart.total_items,2);
        assert.equal(store.getState().pending,0);
    });
    it('reuses request IDs for retries but changes them for another cart or address', () => {
        const first = checkout(1,'signature');
        assert.equal(checkout(1,'signature'),first);
        const changed = checkout(1,'new-signature');
        assert.notEqual(changed,first);
        assert.notEqual(checkout(2,'new-signature'),changed);
        clearCheckout();
        assert.notEqual(checkout(1,'signature'),first);
    });
    it('recovers from invalid saved checkout state', () => {
        values.set('checkout_request','not-json');
        assert.match(checkout(1,'signature'), /^[0-9a-f-]{36}$/);
    });
});
