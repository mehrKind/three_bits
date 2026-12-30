import { beforeEach, afterEach, describe, it, mock } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';
import axios, { AxiosError } from 'axios';
// Run the browser module with its actual Axios dependency and browser storage.
// Node's VM avoids the repository's incompatible Vite 8 / Vitest 2 transforms.
const sandbox = vm.createContext({FormData, Event});
const axiosModule = new vm.SyntheticModule(['default'], function () {this.setExport('default', axios);}, {context: sandbox});
const storageModule = new vm.SourceTextModule(await readFile(new URL('../src/utils/helpers/tokenStorage.js', import.meta.url), 'utf8'), {context: sandbox});
const module = new vm.SourceTextModule(await readFile(new URL('../src/constants/axios-interceptor.js', import.meta.url), 'utf8'), {
    context: sandbox,
    initializeImportMeta(meta) {meta.env = {};},
});
await module.link(name => name === 'axios' ? axiosModule : storageModule);
await module.evaluate();
const client = module.namespace.default;
let dispatchCount;
let originalPost;
const calls = fn => {const wrapped = (...args) => {wrapped.calls.push(args); return fn(...args);}; wrapped.calls = []; return wrapped;};

beforeEach(() => {
    const values = new Map();
    sandbox.localStorage = {
        getItem: key => values.get(key) || null,
        setItem: (key, value) => values.set(key, value),
        removeItem: key => values.delete(key),
    };
    dispatchCount = 0;
    originalPost = axios.post;
    sandbox.window = {dispatchEvent: () => {dispatchCount++;}};
});
afterEach(() => { axios.post = originalPost; mock.restoreAll(); });
const success = config => ({config, status: 200, statusText: 'OK', headers: {}, data: {ok: true}});
const unauthorized = config => new AxiosError('Expired', 'ERR_BAD_REQUEST', config, null, {status: 401, data: {detail: 'Expired'}});

describe('authenticated API requests', () => {
    it('adds the stored access token', async () => {
        sandbox.localStorage.setItem('access_token', 'access');
        const adapter = calls(async config => success(config));
        await client.get('/accounts/me/', {adapter});
        assert.equal(adapter.calls[0][0].headers.Authorization, 'Bearer access');
    });
    it('refreshes concurrent expired requests once and retries with the rotated token', async () => {
        sandbox.localStorage.setItem('access_token', 'old');
        sandbox.localStorage.setItem('refresh_token', 'refresh');
        const refresh = axios.post = calls(async () => {
            await new Promise(resolve => setTimeout(resolve, 10));
            return {data: {access: 'new', refresh: 'rotated'}};
        });
        const adapter = calls(async config => {
            if (config.headers.Authorization === 'Bearer old') throw unauthorized(config);
            return success(config);
        });
        const results = await Promise.all([client.get('/accounts/me/', {adapter}), client.get('/orders/', {adapter})]);
        assert.ok(results.every(result => result.status === 200));
        assert.equal(refresh.calls.length, 1);
        assert.equal(sandbox.localStorage.getItem('refresh_token'), 'rotated');
        assert.equal(adapter.calls.length, 4);
    });
    it('keeps server field errors available to forms', async () => {
        const data = {email: ['This email is already used.']};
        const adapter = async config => {throw new AxiosError('Bad request', 'ERR_BAD_REQUEST', config, null, {status: 400, data});};
        try {await client.patch('/accounts/me/', {}, {adapter}); throw new Error('Expected rejection');}
        catch (error) {
            assert.deepEqual(error.response.data, data);
            assert.match(error.message, /This email is already used/);
        }
    });
    it('clears rejected credentials and does not retry indefinitely', async () => {
        sandbox.localStorage.setItem('access_token', 'expired');
        sandbox.localStorage.setItem('refresh_token', 'invalid');
        axios.post = async () => {throw {response: {status: 401}};};
        const adapter = calls(async config => {throw unauthorized(config);});
        await assert.rejects(client.get('/accounts/me/', {adapter}));
        assert.equal(sandbox.localStorage.getItem('access_token'), null);
        assert.equal(sandbox.localStorage.getItem('refresh_token'), null);
        assert.equal(adapter.calls.length, 1);
        assert.equal(dispatchCount, 1);
    });
});
