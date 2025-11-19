import { fetchMangaList } from './data.js';
import { updateUserAvatar } from './auth.js';

updateUserAvatar();

let currentManga = [];

function renderMangaGrid(mangaToRender = currentManga) {
  const grid = document.getElementById('mangaGrid');
  if (!grid) return;

  if (!mangaToRender || mangaToRender.length === 0) {
    grid.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: var(--text-secondary);">
        <p>No manga found matching your search.</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = mangaToRender.map(manga => `
    <a href="manga-details.html?id=${manga.id}" class="manga-card">
      <div class="manga-cover">
        <img src="${manga.cover}" alt="${manga.title}" />
        <div class="manga-overlay">
          <span class="manga-rating">⭐ ${manga.rating}</span>
        </div>
      </div>
      <div class="manga-info">
        <h3>${manga.title}</h3>
        <p class="manga-meta">
          <span class="status-badge">${manga.status}</span>
        </p>
      </div>
    </a>
  `).join('');
}

// Search functionality
function setupSearch() {
  const searchInput = document.getElementById('searchInput');
  if (!searchInput) return;

  searchInput.addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase().trim();
    
    if (query === '') {
      renderMangaGrid(currentManga);
      return;
    }

    const filtered = currentManga.filter(manga => 
      manga.title.toLowerCase().includes(query) ||
      (manga.genre && manga.genre.some(g => g.toLowerCase().includes(query))) ||
      (manga.description && manga.description.toLowerCase().includes(query))
    );

    renderMangaGrid(filtered);
  });
}

async function loadManga() {
  const grid = document.getElementById('mangaGrid');
  if (!grid) return;

  grid.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: var(--text-secondary);">Loading manga...</div>';

  try {
    const data = await fetchMangaList();
    currentManga = data || [];
    renderMangaGrid(currentManga);
  } catch (error) {
    console.error('Error loading manga:', error);
    grid.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 40px; color: var(--text-secondary);">Failed to load manga.</div>';
  }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  loadManga();
  setupSearch();
});
