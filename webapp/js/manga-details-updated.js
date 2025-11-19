/**
 * Updated manga-details.js - Fetches manga details from backend API
 */
import { fetchMangaById, getMangaById } from './data.js';

// Format date
function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', { 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric' 
  });
}

// Create chapter list item
function createChapterItem(manga, chapter) {
  const item = document.createElement('a');
  item.href = `reading.html?manga=${manga.id}&chapter=${chapter.number}`;
  item.className = 'chapter-item';
  
  item.innerHTML = `
    <div class="chapter-info">
      <span class="chapter-number">Chapter ${chapter.number}</span>
      <span class="chapter-date">${formatDate(chapter.created_at)}</span>
    </div>
    <div class="chapter-meta">
      <span class="chapter-pages">${chapter.pages_count} pages</span>
      <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <polyline points="9 18 15 12 9 6"></polyline>
      </svg>
    </div>
  `;
  
  return item;
}

// Load manga details
async function loadMangaDetails() {
  const params = new URLSearchParams(window.location.search);
  const mangaId = params.get('id');
  
  if (!mangaId) {
    showError('No manga ID provided');
    return;
  }
  
  const detailsContainer = document.getElementById('mangaDetails');
  
  if (!detailsContainer) {
    console.error('Manga details container not found');
    return;
  }
  
  // Show loading state
  detailsContainer.innerHTML = '<div class="loading">Loading manga details...</div>';
  
  try {
    // Try to fetch from backend
    let manga = await fetchMangaById(mangaId);
    
    // Fallback to local data if backend fails
    if (!manga) {
      console.warn('Using fallback manga data');
      manga = getMangaById(mangaId);
      
      if (!manga) {
        showError('Manga not found');
        return;
      }
      
      // Add mock chapters for fallback data
      manga.chapters = Array.from({ length: manga.chapters || 10 }, (_, i) => ({
        id: i + 1,
        number: i + 1,
        pages_count: 40 + Math.floor(Math.random() * 20),
        created_at: new Date().toISOString()
      }));
    }
    
    // Render manga details
    renderMangaDetails(manga);
    
    // Update start reading button
    const startBtn = document.getElementById('startReadingBtn');
    if (startBtn && manga.chapters && manga.chapters.length > 0) {
      startBtn.style.display = 'block';
      startBtn.onclick = () => {
        window.location.href = `reading.html?manga=${manga.id}&chapter=1`;
      };
    }
    
  } catch (error) {
    console.error('Error loading manga details:', error);
    showError('Failed to load manga details');
  }
}

// Render manga details
function renderMangaDetails(manga) {
  const detailsContainer = document.getElementById('mangaDetails');
  
  detailsContainer.innerHTML = `
    <div class="manga-header">
      <div class="manga-cover-large">
        <img src="${manga.cover}" alt="${manga.title}">
      </div>
      <div class="manga-header-info">
        <h1 class="manga-title-large">${manga.title}</h1>
        <p class="manga-description">${manga.description}</p>
        <div class="manga-stats">
          <div class="stat-item">
            <span class="stat-label">Chapters</span>
            <span class="stat-value">${manga.chapters ? manga.chapters.length : 0}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">Status</span>
            <span class="stat-value">Ongoing</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="chapters-section">
      <h2 class="section-title">Chapters</h2>
      <div class="chapter-list" id="chapterList">
        ${manga.chapters && manga.chapters.length > 0 
          ? manga.chapters.map(ch => createChapterItem(manga, ch).outerHTML).join('')
          : '<p class="empty-state">No chapters available</p>'
        }
      </div>
    </div>
  `;
}

// Show error message
function showError(message) {
  const detailsContainer = document.getElementById('mangaDetails');
  detailsContainer.innerHTML = `
    <div class="error-state">
      <p>${message}</p>
      <a href="index.html" class="btn-primary">Back to Home</a>
    </div>
  `;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  loadMangaDetails();
});

// Export for use in other modules
export { loadMangaDetails };
