import axios from 'axios';

const API_URL = import.meta.env.PROD ? '' : 'http://localhost:8000';

const api = axios.create({
    baseURL: API_URL,
});

export const getHealth = () => api.get('/health');
export const trainModels = () => api.post('/train');
export const getDishForecast = () => api.get('/forecast');
export const getIngredientForecast = () => api.get('/ingredients/forecast');
export const getIngredientRestock = () => api.get('/ingredients/restock');
export const getEdaStats = () => api.get('/eda/stats');

export const updateInventory = (items) => api.post('/inventory/update', items);
export const updateMapping = (items) => api.post('/mapping/update', items);

// Mock for reorder suggestions if needed, but ingredient restock is the main one now
export const getDishReorder = (stock) => api.post('/reorder-suggestions', { stock });

export default api;
