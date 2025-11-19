import { getMangaById } from './data.js';
import { isSubscribed } from './auth.js';

const MAX_FREE_PAGES = 5;
let currentPage = 1;
let pagesRead = 0;
let mangaId = null;
let manga = null;
const totalPages = 20;

function getUrlParams() {
  const params = new URLSearchParams(window.location.search);
  return {
    id: params.get('id')
  };
}

function initReading() {
  const { id } = getUrlParams();
  if (!id) {
    document.getElementById('readingContent').innerHTML = '<p>Manga not found</p>';
    return;
  }

  mangaId = id;
  manga = getMangaById(id);
  if (!manga) {
    document.getElementById('readingContent').innerHTML = '<p>Manga not found</p>';
    return;
  }

  document.getElementById('mangaTitle').textContent = manga.title;
  document.getElementById('totalPages').textContent = totalPages;

  // Load pages read from localStorage
  const saved = localStorage.getItem(`manga_${id}_pages`);
  if (saved) {
    pagesRead = parseInt(saved);
  }

  // Set initial page
  const pageParam = new URLSearchParams(window.location.search).get('page');
  if (pageParam) {
    currentPage = parseInt(pageParam);
  }

  renderPage();
  setupControls();
}

function renderPage() {
  const subscribed = isSubscribed();
  const contentEl = document.getElementById('readingContent');
  const controlsEl = document.getElementById('readingControls');

  if (!subscribed && currentPage > MAX_FREE_PAGES) {
    contentEl.innerHTML = `
      <div class="locked-page">
        <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
          <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
        </svg>
        <h2>Subscribe to Continue Reading</h2>
        <p>You've reached the free reading limit of ${MAX_FREE_PAGES} pages.</p>
        <p>Subscribe now to read the full manga!</p>
        <button class="subscribe-cta-btn" onclick="window.location.href='payment.html'">
          Subscribe Now
        </button>
        <button class="back-btn" onclick="window.location.href='manga-details.html?id=${mangaId}'">
          Back to Manga Details
        </button>
      </div>
    `;
    controlsEl.style.display = 'none';
    return;
  }

  // Generate page image URL (using placeholder)
  const pageImage = `https://images.unsplash.com/photo-1578632767115-351597cf2477?w=800&h=1200&fit=crop&sig=${currentPage}`;

  contentEl.innerHTML = `
    <div class="page-container">
      <img src="${pageImage}" alt="Page ${currentPage}" class="manga-page" />
      ${!subscribed && pagesRead >= MAX_FREE_PAGES && currentPage === MAX_FREE_PAGES ? `
        <div class="limit-warning">
          <p>You've read ${MAX_FREE_PAGES} free pages. Subscribe to continue!</p>
        </div>
      ` : ''}
    </div>
  `;

  controlsEl.style.display = 'flex';
  updateControls();
}

function updateControls() {
  const subscribed = isSubscribed();
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  const currentPageEl = document.getElementById('currentPage');
  const pageIndicator = document.getElementById('pageIndicator');

  currentPageEl.textContent = currentPage;
  pageIndicator.textContent = `${currentPage} / ${totalPages}`;

  prevBtn.disabled = currentPage === 1;

  if (subscribed) {
    nextBtn.disabled = currentPage >= totalPages;
  } else {
    nextBtn.disabled = currentPage >= totalPages || pagesRead >= MAX_FREE_PAGES;
  }
}

function setupControls() {
  const closeBtn = document.getElementById('closeBtn');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');

  closeBtn.onclick = () => {
    window.location.href = `manga-details.html?id=${mangaId}`;
  };

  prevBtn.onclick = () => {
    if (currentPage > 1) {
      currentPage--;
      updateURL();
      renderPage();
    }
  };

  nextBtn.onclick = () => {
    const subscribed = isSubscribed();
    if (subscribed) {
      if (currentPage < totalPages) {
        currentPage++;
        if (currentPage > pagesRead) {
          pagesRead = currentPage;
          localStorage.setItem(`manga_${mangaId}_pages`, pagesRead.toString());
        }
        updateURL();
        renderPage();
      }
    } else {
      if (currentPage < totalPages && pagesRead < MAX_FREE_PAGES) {
        currentPage++;
        if (currentPage > pagesRead) {
          pagesRead = currentPage;
          localStorage.setItem(`manga_${mangaId}_pages`, pagesRead.toString());
        }
        updateURL();
        renderPage();
      }
    }
  };
}

function updateURL() {
  const url = new URL(window.location);
  url.searchParams.set('page', currentPage);
  window.history.pushState({}, '', url);
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initReading);
} else {
  initReading();
}

