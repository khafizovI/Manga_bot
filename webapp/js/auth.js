// Telegram WebApp API integration
const tg = window.Telegram?.WebApp;

// Initialize Telegram WebApp
if (tg) {
  tg.ready();
  tg.expand();
}

// Get Telegram user data
export function getTelegramUser() {
  if (tg && tg.initDataUnsafe && tg.initDataUnsafe.user) {
    const tgUser = tg.initDataUnsafe.user;
    return {
      id: tgUser.id,
      username: tgUser.username || `user_${tgUser.id}`,
      first_name: tgUser.first_name,
      last_name: tgUser.last_name,
      photo_url: tgUser.photo_url
    };
  }
  return null;
}

// Auth utility functions
export function getUser() {
  // First try to get from Telegram WebApp
  const tgUser = getTelegramUser();
  if (tgUser) {
    return {
      name: tgUser.username,
      tg_id: tgUser.id,
      avatar: tgUser.photo_url || null
    };
  }
  
  // Fallback to localStorage for development
  const saved = localStorage.getItem('manga_user');
  return saved ? JSON.parse(saved) : null;
}

export function getSubscription() {
  const saved = localStorage.getItem('manga_subscription');
  if (!saved) return null;
  const sub = JSON.parse(saved);
  // Check if expired
  if (new Date(sub.expiresAt) < new Date()) {
    localStorage.removeItem('manga_subscription');
    return null;
  }
  return sub;
}

export async function isSubscribed() {
  const user = getUser();
  if (!user || !user.tg_id) return false;
  
  // Try to fetch from backend
  try {
const LOCAL_HOSTS = ['localhost', '127.0.0.1'];
const API_BASE_URL = LOCAL_HOSTS.includes(window.location.hostname)
  ? 'http://localhost:8000'
  : 'https://your-backend-url.com';
    const response = await fetch(`${API_BASE_URL}/api/profile/${user.tg_id}`);
    if (response.ok) {
      const data = await response.json();
      return data.has_subscription || false;
    }
  } catch (error) {
    console.error('Error checking subscription:', error);
  }
  
  // Fallback to localStorage
  const sub = getSubscription();
  return sub !== null && new Date(sub.expiresAt) > new Date();
}

export function login(userData) {
  localStorage.setItem('manga_user', JSON.stringify(userData));
  updateUserAvatar();
}

export function logout() {
  localStorage.removeItem('manga_user');
  localStorage.removeItem('manga_subscription');
  updateUserAvatar();
}

export function setActiveSubscription(subData) {
  localStorage.setItem('manga_subscription', JSON.stringify(subData));
}

export async function getDaysRemaining() {
  const user = getUser();
  if (!user || !user.tg_id) return 0;
  
  // Try to fetch from backend
  try {
    const API_BASE_URL = LOCAL_HOSTS.includes(window.location.hostname)
      ? 'http://localhost:8000'
      : 'https://your-backend-url.com';
    const response = await fetch(`${API_BASE_URL}/api/profile/${user.tg_id}`);
    if (response.ok) {
      const data = await response.json();
      if (data.subscription_until) {
        const expires = new Date(data.subscription_until);
        const now = new Date();
        const diff = expires - now;
        return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)));
      }
    }
  } catch (error) {
    console.error('Error checking subscription days:', error);
  }
  
  // Fallback to localStorage
  const sub = getSubscription();
  if (!sub) return 0;
  const expires = new Date(sub.expiresAt);
  const now = new Date();
  const diff = expires - now;
  return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)));
}

export function updateUserAvatar() {
  const avatarEl = document.getElementById('userAvatar');
  if (!avatarEl) return;
  
  const user = getUser();
  if (user && user.avatar) {
    avatarEl.innerHTML = `<img src="${user.avatar}" alt="${user.name}" style="width: 100%; height: 100%; border-radius: 50%; object-fit: cover;">`;
  } else {
    avatarEl.innerHTML = `
      <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
        <circle cx="12" cy="7" r="4"></circle>
      </svg>
    `;
  }
}

// Initialize avatar on page load
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', updateUserAvatar);
} else {
  updateUserAvatar();
}

