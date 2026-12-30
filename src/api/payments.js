import client from '../constants/axios-interceptor';
export const createPayment = async id => (await client.post(`/payments/orders/${id}/pay/`)).data.data;
export const finishMockPayment = async (authority, success) => (await client.post(`/payments/mock/${authority}/${success ? 'success' : 'failed'}/`)).data;
