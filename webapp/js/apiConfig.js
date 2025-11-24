// Backend base URL for frontend API calls.
// Override with window.__API_BASE_URL__ when embedding the mini app.
const LOCAL_HOSTS = ['localhost', '127.0.0.1'];
const BACKEND_PORT = window.__BACKEND_PORT__ || '9100';

const LOCAL_BACKEND = `http://localhost:${BACKEND_PORT}`;
// Ngrok backend tunnel (keeps frontend working inside Telegram WebApp)
const NGROK_BACKEND = 'https://009eede01919.ngrok-free.app';

export const API_BASE_URL =
  window.__API_BASE_URL__ ||
  (LOCAL_HOSTS.includes(window.location.hostname) ? LOCAL_BACKEND : NGROK_BACKEND);

export { LOCAL_HOSTS };
