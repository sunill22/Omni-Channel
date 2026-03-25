import axios from "axios";

// ================= BASE API INSTANCE =================
const API = axios.create({
  baseURL: "http://localhost:8000"
});

// ================= REQUEST INTERCEPTOR =================
// Automatically attach token to every request
API.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// ================= RESPONSE INTERCEPTOR =================
// Optional: handle global errors
API.interceptors.response.use(
  (response) => response,
  (error) => {
    // You can customize global error handling here if needed
    return Promise.reject(error);
  }
);

// ================= PRODUCT SERVICE FUNCTIONS =================

// Fetch all products for the Products List page
export const getProducts = () => API.get("/api/products");

// Fetch categories
export const getCategories = () => API.get("/api/categories");

// Add a new product
export const addProduct = (productData) =>
  API.post("/api/products", productData);

export default API;