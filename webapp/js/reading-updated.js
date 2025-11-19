/**
 * Updated reading.js - Fetches chapter pages from backend API
 */
import { fetchChapterPages } from './data.js';

let currentPage = 0;
let totalPages = 0;
let pages = [];

// Load chapter pages
async function loadChapter() {
  const params = new URLSearchParams(window.location.search);
  const mangaId = params.get('manga');
  const chapterNumber = params.get('chapter');
  
  if (!mangaId || !chapterNumber) {
    showError('Invalid chapter URL');
    return;
  }
  
  const pagesContainer = document.getElementById('pagesContainer');
  
  if (!pagesContainer) {
    console.error('Pages container not found');
    return;
  }
  
  // Show loading state
  pagesContainer.innerHTML = '<div class="loading">Loading chapter...</div>';
  
  try {
    // Fetch chapter pages from backend
    const chapter = await fetchChapterPages(mangaId, chapterNumber);
    
    if (!chapter || !chapter.pages || chapter.pages.length === 0) {
      showError('Chapter not found or has no pages');
      return;
    }
    
    // Store pages data
    pages = chapter.pages;
    totalPages = pages.length;
    currentPage = 0;
    
    // Render pages
    renderPages();
    
    // Update chapter info
    updateChapterInfo(mangaId, chapterNumber);
    
    // Setup navigation
    setupNavigation(mangaId, chapterNumber);
    
  } catch (error) {
    console.error('Error loading chapter:', error);
    showError('Failed to load chapter pages');
  }
}

// Render all pages
function renderPages() {
  const pagesContainer = document.getElementById('pagesContainer');
  pagesContainer.innerHTML = '';
  
  pages.forEach((pageUrl, index) => {
    const pageDiv = document.createElement('div');
    pageDiv.className = 'manga-page';
    pageDiv.id = `page-${index}`;
    
    const img = document.createElement('img');
    img.src = pageUrl;
    img.alt = `Page ${index + 1}`;
    img.loading = 'lazy';
    img.onerror = () => {
      img.src = 'https://via.placeholder.com/800x1200?text=Image+Not+Found';
    };
    
    pageDiv.appendChild(img);
    pagesContainer.appendChild(pageDiv);
  });
  
  // Update page counter
  updatePageCounter();
}

// Update chapter info
function updateChapterInfo(mangaId, chapterNumber) {
  const titleElement = document.querySelector('.reading-header h1');
  if (titleElement) {
    titleElement.textContent = `Chapter ${chapterNumber}`;
  }
}

// Setup navigation buttons
function setupNavigation(mangaId, chapterNumber) {
  const prevBtn = document.getElementById('prevChapterBtn');
  const nextBtn = document.getElementById('nextChapterBtn');
  const backBtn = document.getElementById('backToDetailsBtn');
  
  if (backBtn) {
    backBtn.onclick = () => {
      window.location.href = `manga-details.html?id=${mangaId}`;
    };
  }
  
  if (prevBtn) {
    const prevChapter = parseInt(chapterNumber) - 1;
    if (prevChapter > 0) {
      prevBtn.style.display = 'block';
      prevBtn.onclick = () => {
        window.location.href = `reading.html?manga=${mangaId}&chapter=${prevChapter}`;
      };
    } else {
      prevBtn.style.display = 'none';
    }
  }
  
  if (nextBtn) {
    const nextChapter = parseInt(chapterNumber) + 1;
    nextBtn.style.display = 'block';
    nextBtn.onclick = () => {
      window.location.href = `reading.html?manga=${mangaId}&chapter=${nextChapter}`;
    };
  }
}

// Update page counter
function updatePageCounter() {
  const counterElement = document.getElementById('pageCounter');
  if (counterElement) {
    counterElement.textContent = `${currentPage + 1} / ${totalPages}`;
  }
}

// Show error message
function showError(message) {
  const pagesContainer = document.getElementById('pagesContainer');
  pagesContainer.innerHTML = `
    <div class="error-state">
      <p>${message}</p>
      <a href="index.html" class="btn-primary">Back to Home</a>
    </div>
  `;
}

// Scroll to specific page
function scrollToPage(pageIndex) {
  const pageElement = document.getElementById(`page-${pageIndex}`);
  if (pageElement) {
    pageElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
    currentPage = pageIndex;
    updatePageCounter();
  }
}

// Track scroll position to update current page
function trackScrollPosition() {
  const pageElements = document.querySelectorAll('.manga-page');
  const scrollPosition = window.scrollY + window.innerHeight / 2;
  
  pageElements.forEach((element, index) => {
    const rect = element.getBoundingClientRect();
    const elementTop = rect.top + window.scrollY;
    const elementBottom = elementTop + rect.height;
    
    if (scrollPosition >= elementTop && scrollPosition <= elementBottom) {
      currentPage = index;
      updatePageCounter();
    }
  });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  loadChapter();
  
  // Track scroll for page counter
  window.addEventListener('scroll', () => {
    if (totalPages > 0) {
      trackScrollPosition();
    }
  });
});

// Export for use in other modules
export { loadChapter, scrollToPage };
