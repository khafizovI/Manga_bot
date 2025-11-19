import { getUser, getSubscription, isSubscribed, getDaysRemaining, login, logout, setActiveSubscription, updateUserAvatar } from './auth.js';

updateUserAvatar();

async function renderProfile() {
  const user = getUser();
  const subscription = getSubscription();
  const subscribed = await isSubscribed();
  const daysRemaining = await getDaysRemaining();
  const container = document.getElementById('profileContainer');

  if (!user) {
    container.innerHTML = `
      <div class="profile-header">
        <div class="profile-avatar">
          <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
            <circle cx="12" cy="7" r="4"></circle>
          </svg>
        </div>
        <h1>Guest User</h1>
      </div>

      <div class="auth-section">
        <p style="text-align: center; color: var(--text-secondary); padding: 20px;">
          Please open this app from Telegram bot to access your profile.
        </p>
      </div>
    `;
  } else {
    // Fetch full profile data from backend
    let profileData = null;
    try {
      const LOCAL_HOSTS = ['localhost', '127.0.0.1'];
      const API_BASE_URL = LOCAL_HOSTS.includes(window.location.hostname)
        ? 'http://localhost:8000'
        : 'https://your-backend-url.com';
      const response = await fetch(`${API_BASE_URL}/api/profile/${user.tg_id}`);
      if (response.ok) {
        profileData = await response.json();
      }
    } catch (error) {
      console.error('Error fetching profile:', error);
    }
    // Format dates
    const formatDate = (dateStr) => {
      if (!dateStr) return 'N/A';
      const date = new Date(dateStr);
      return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    };

    container.innerHTML = `
      <div class="profile-header">
        <div class="profile-avatar">
          ${user.avatar ? `<img src="${user.avatar}" alt="${user.name}" />` : `
            <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
          `}
        </div>
        <h1>${user.name}</h1>
        <p class="user-id">Telegram ID: ${user.tg_id}</p>
      </div>

      <div class="subscription-section">
        <h2>Subscription Status</h2>
        ${subscribed ? `
          <div class="subscription-active">
            <div class="subscription-info">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="1" y="4" width="22" height="16" rx="2" ry="2"></rect>
                <line x1="1" y1="10" x2="23" y2="10"></line>
              </svg>
              <div>
                <p class="subscription-status">Active Subscription</p>
                <p class="subscription-days">${daysRemaining} days remaining</p>
              </div>
            </div>
            ${profileData && profileData.subscription_started_at ? `
              <div class="subscription-dates">
                <div class="date-item">
                  <span class="date-label">Started:</span>
                  <span class="date-value">${formatDate(profileData.subscription_started_at)}</span>
                </div>
                <div class="date-item">
                  <span class="date-label">Expires:</span>
                  <span class="date-value">${formatDate(profileData.subscription_until)}</span>
                </div>
              </div>
            ` : ''}
          </div>
        ` : `
          <div class="subscription-inactive">
            <p>No active subscription</p>
            <p class="subscription-limit">Limited to 5 pages per manga</p>
            <button class="subscribe-btn" onclick="window.location.href='payment.html'">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="1" y="4" width="22" height="16" rx="2" ry="2"></rect>
                <line x1="1" y1="10" x2="23" y2="10"></line>
              </svg>
              Subscribe Now
            </button>
          </div>
        `}
      </div>

    `;
  }
}


if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', async () => await renderProfile());
} else {
  (async () => await renderProfile())();
}
