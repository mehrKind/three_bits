import { Navigate, useLocation } from 'react-router-dom';
export default function LegacyProductSearch() {
    const location = useLocation();
    return <Navigate replace to={{pathname: '/products', search: location.search, hash: location.hash}}/>;
}
