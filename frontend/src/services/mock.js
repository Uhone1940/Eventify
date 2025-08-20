// Mock authentication service for frontend-only testing

export const mockLogin = async (email, password) => {
  // Simulate API delay
  await new Promise(resolve => setTimeout(resolve, 500));
  
  // Demo credentials that work
  const validCredentials = [
    { email: 'demo@eventify.com', password: 'demo123' },
    { email: 'user@eventify.com', password: 'password123' },
    { email: 'admin@eventify.com', password: 'admin123' }
  ];

  const isValidCredential = validCredentials.some(
    cred => cred.email === email && cred.password === password
  );

  if (isValidCredential) {
    // Mock successful login response
    const mockUser = {
      id: '1',
      email: email,
      name: email.split('@')[0],
      avatar: null,
      preferences: {
        notifications: true,
        newsletter: true
      }
    };

    // Store in localStorage to simulate session
    localStorage.setItem('eventify_user', JSON.stringify(mockUser));
    localStorage.setItem('eventify_token', 'mock_jwt_token_123');

    return {
      success: true,
      message: 'Login successful',
      user: mockUser,
      token: 'mock_jwt_token_123'
    };
  } else {
    return {
      success: false,
      message: 'Invalid email or password. Try demo@eventify.com / demo123'
    };
  }
};

export const mockForgotPassword = async (email) => {
  // Simulate API delay
  await new Promise(resolve => setTimeout(resolve, 800));

  // Mock email validation
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    return {
      success: false,
      message: 'Please enter a valid email address'
    };
  }

  return {
    success: true,
    message: 'Password reset instructions sent to your email'
  };
};

export const mockLogout = () => {
  localStorage.removeItem('eventify_user');
  localStorage.removeItem('eventify_token');
  return { success: true };
};

export const getCurrentUser = () => {
  const user = localStorage.getItem('eventify_user');
  const token = localStorage.getItem('eventify_token');
  
  if (user && token) {
    return {
      user: JSON.parse(user),
      token: token,
      isAuthenticated: true
    };
  }
  
  return {
    user: null,
    token: null,
    isAuthenticated: false
  };
};