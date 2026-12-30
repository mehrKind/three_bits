const key = 'checkout_request';
export function checkoutRequest(addressId, signature) {
    let previous;
    try {previous = JSON.parse(sessionStorage.getItem(key));} catch { /* invalid saved state */ }
    if (previous?.addressId === addressId && previous?.signature === signature) return previous.requestId;
    const requestId = crypto.randomUUID();
    sessionStorage.setItem(key, JSON.stringify({addressId, signature, requestId}));
    return requestId;
}
export function clearCheckoutRequest() {sessionStorage.removeItem(key);}
