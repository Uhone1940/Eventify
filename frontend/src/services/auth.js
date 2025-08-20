import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api/auth`;

// Create axios instance with interceptors
const authApi = axios.create({
  baseURL: API,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
authApi.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('eventify_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
authApi.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Clear invalid token
      localStorage.removeItem('eventify_token');
      localStorage.removeItem('eventify_user');
      
      // Don't redirect on login/register endpoints
      const isAuthEndpoint = error.config.url?.includes('/login') || 
                           error.config.url?.includes('/register') ||
                           error.config.url?.includes('/forgot-password');
      
      if (!isAuthEndpoint) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Authentication functions
export const authService = {
  // Login user
  async login(email, password) {
    try {
      const response = await authApi.post('/login', {
        email,
        password
      });
      
      const { success, message, user, token } = response.data;
      
      if (success && token) {
        localStorage.setItem('eventify_token', token);
        localStorage.setItem('eventify_user', JSON.stringify(user));
        
        return {
          success: true,
          message,
          user,
          token
        };
      } else {
        return {
          success: false,
          message: message || 'Login failed'
        };
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'An error occurred during login';
      
      return {
        success: false,
        message: errorMessage
      };
    }
  },

  // Register user
  async register(name, email, password) {
    try {
      const response = await authApi.post('/register', {
        name,
        email,
        password
      });
      
      const { success, message, user, token } = response.data;
      
      if (success && token) {
        localStorage.setItem('eventify_token', token);
        localStorage.setItem('eventify_user', JSON.stringify(user));
        
        return {
          success: true,
          message,
          user,
          token
        };
      } else {
        return {
          success: false,
          message: message || 'Registration failed'
        };
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'An error occurred during registration';
      
      return {
        success: false,
        message: errorMessage
      };
    }
  },

  // Forgot password
  async forgotPassword(email) {
    try {
      const response = await authApi.post('/forgot-password', {
        email
      });
      
      return {
        success: true,
        message: response.data.message
      };
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          'An error occurred while processing your request';
      
      return {
        success: false,
        message: errorMessage
      };
    }
  },

  // Get current user info
  async getCurrentUser() {
    try {
      const response = await authApi.get('/me');
      return {
        success: true,
        user: response.data
      };
    } catch (error) {
      return {
        success: false,
        message: 'Failed to get user information'
      };
    }
  },

  // Logout user
  async logout() {
    try {
      await authApi.post('/logout');
    } catch (error) {
      // Ignore logout errors, clear local data anyway
      console.warn('Logout request failed:', error.message);
    } finally {
      // Always clear local storage
      localStorage.removeItem('eventify_token');
      localStorage.removeItem('eventify_user');
    }
    
    return { success: true };
  },

  // Check if user is authenticated
  isAuthenticated() {
    const token = localStorage.getItem('eventify_token');
    const user = localStorage.getItem('eventify_user');
    return !!(token && user);
  },

  // Get stored user data
  getStoredUser() {
    try {
      const user = localStorage.getItem('eventify_user');
      const token = localStorage.getItem('eventify_token');
      
      if (user && token) {
        return {
          user: JSON.parse(user),
          token,
          isAuthenticated: true
        };
      }
    } catch (error) {
      console.error('Error parsing stored user:', error);
      // Clear corrupted data
      localStorage.removeItem('eventify_user');
      localStorage.removeItem('eventify_token');
    }
    
    return {
      user: null,
      token: null,
      isAuthenticated: false
    };
  },

  // Get auth token
  getToken() {
    return localStorage.getItem('eventify_token');
  }
};

export default authService;