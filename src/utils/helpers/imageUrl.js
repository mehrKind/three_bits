const API_BASE_URL =
import.meta.env.VITE_API_BASE_URL ||
"http://127.0.0.1:8000/api/v1";

const API_SERVER_URL = API_BASE_URL.replace(/\/api\/v1\/?$/, "");

export const getImageUrl = (image) => {
if (!image) return "";


if (image.startsWith("http://") || image.startsWith("https://")) {
    return image;
}

return `${API_SERVER_URL}/${image.replace(/^\/+/, "")}`;


};
