import { Navigate, useLocation } from 'react-router-dom';
import { getAccessToken, getRefreshToken } from '../utils/helpers/tokenStorage';
const ProtectedRoute = ({ children }) => {
    const location = useLocation();
    if (!getAccessToken() && !getRefreshToken()) {
        return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
    }
    return children;
};
export default ProtectedRoute;
