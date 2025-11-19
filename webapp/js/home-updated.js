/**
 * Updated home.js - Fetches manga from backend API
 */
import { fetchMangaList, mangaList } from './data.js';

// Create manga card element
function createMangaCard(manga) {
  const card = document.createElement('a');
  card.href = `manga-details.html?id=${manga.id}`;
  card.className = 'manga-card';
  
  card.innerHTML = `
    <div class="manga-cover">
      <img src="${manga.cover}" alt="${manga.title}" loading="lazy">
    </div>
    <div class="manga-info">
      <h3 class="manga-title">${manga.title}</h3>
      <p class="manga-chapters">${manga.chapters} chapters</p>
    </div>
  `;
  
  return card;
}

// Load manga from backend
async function loadManga() {
  const mangaGrid = document.getElementById('mangaGrid');
  
  if (!mangaGrid) {
    console.error('Manga grid element not found');
    return;
  }
  
  // Show loading state
  mangaGrid.innerHTML = '<div class="loading">Loading manga...</div>';
  
  try {
    // Try to fetch from backend
    let mangaData = await fetchMangaList();
    
    // Fallback to hardcoded data if backend fails
    if (!mangaData || mangaData.length === 0) {
      console.warn('Using fallback manga data');
      mangaData = mangaList;
    }
    
    // Clear loading state
    mangaGrid.innerHTML = '';
    
    if (mangaData.length === 0) {
      mangaGrid.innerHTML = '<div class="empty-state">No manga available yet</div>';
      return;
    }
    
    // Create and append manga cards
    mangaData.forEach(manga => {
      const card = createMangaCard(manga);
      mangaGrid.appendChild(card);
    });
    
  } catch (error) {
    console.error('Error loading manga:', error);
    mangaGrid.innerHTML = '<div class="error-state">Failed to load manga. Please try again later.</div>';
  }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  loadManga();
});

// Export for use in other modules
export { loadManga };
