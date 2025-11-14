import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000/api/users/admin/';

const adminService = {
  // Obtener estadísticas de usuarios
  getStats: async () => {
    try {
      const response = await axios.get(`${API_URL}stats/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al obtener estadísticas' };
    }
  },

  // Listar todos los usuarios con filtros
  getUsers: async (filters = {}) => {
    try {
      const params = new URLSearchParams();
      
      if (filters.search) params.append('search', filters.search);
      if (filters.is_premium !== undefined) params.append('is_premium', filters.is_premium);
      if (filters.is_active !== undefined) params.append('is_active', filters.is_active);
      if (filters.is_staff !== undefined) params.append('is_staff', filters.is_staff);
      
      const response = await axios.get(`${API_URL}users/?${params.toString()}`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al obtener usuarios' };
    }
  },

  // Obtener detalles de un usuario
  getUserDetail: async (userId) => {
    try {
      const response = await axios.get(`${API_URL}users/${userId}/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al obtener detalles del usuario' };
    }
  },

  // Actualizar usuario
  updateUser: async (userId, userData) => {
    try {
      const response = await axios.put(`${API_URL}users/${userId}/update/`, userData);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al actualizar usuario' };
    }
  },

  // Eliminar usuario
  deleteUser: async (userId) => {
    try {
      const response = await axios.delete(`${API_URL}users/${userId}/delete/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al eliminar usuario' };
    }
  },

  // Activar/desactivar usuario
  toggleUserStatus: async (userId) => {
    try {
      const response = await axios.post(`${API_URL}users/${userId}/toggle-status/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al cambiar estado del usuario' };
    }
  },

  // Activar/desactivar premium
  togglePremium: async (userId) => {
    try {
      const response = await axios.post(`${API_URL}users/${userId}/toggle-premium/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || { message: 'Error al cambiar estado premium' };
    }
  },
};

export default adminService;
