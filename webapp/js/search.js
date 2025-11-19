import { searchManga, genres, mangaList } from './data.js';
import { updateUserAvatar } from './auth.js';

updateUserAvatar();

let filters = {
  genre: 'All',
  year: '',
  status: 'All'
};

function initFilters() {
  const genreSelect = document.getElementById('genreFilter');
  const yearSelect = document.getElementById('yearFilter');

  // Populate genres
  genres.forEach(genre => {
    const option = document.createElement('option');
    option.value = genre;
    option.textContent = genre;
    genreSelect.appendChild(option);
  });

  // Populate years
  const currentYear = new Date().getFullYear();
  for (let year = currentYear; year >= currentYear - 30; year--) {
    const option = document.createElement('option');
    option.value = year;
    option.textContent = year;
    yearSelect.appendChild(option);
  }
}

function renderResults(query = '', currentFilters = filters) {
  const results = searchManga(query, currentFilters);
  const resultsEl = document.getElementById('searchResults');

  if (results.length > 0) {
    resultsEl.innerHTML = `
      <h3 class="results-count">${results.length} results found</h3>
      <div class="results-grid">
        ${results.map(manga => `
          <a href="manga-details.html?id=${manga.id}" class="manga-card">
            <div class="manga-cover">
              <img src="${manga.cover}" alt="${manga.title}" />
              <div class="manga-overlay">
                <span class="manga-rating">⭐ ${manga.rating}</span>
              </div>
            </div>
            <div class="manga-info">
              <h3>${manga.title}</h3>
              <p class="manga-meta">${manga.status} • ${manga.chapters} chapters</p>
            </div>
          </a>
        `).join('')}
      </div>
    `;
  } else if (query || currentFilters.genre !== 'All' || currentFilters.year || currentFilters.status !== 'All') {
    resultsEl.innerHTML = `
      <div class="no-results">
        <p>No manga found matching your search.</p>
      </div>
    `;
  } else {
    resultsEl.innerHTML = `
      <div class="search-placeholder">
        <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="11" cy="11" r="8"></circle>
          <path d="m21 21-4.35-4.35"></path>
        </svg>
        <p>Start typing to search for manga</p>
      </div>
    `;
  }
}

function setupEventListeners() {
  const searchInput = document.getElementById('searchInput');
  const filterButton = document.getElementById('filterButton');
  const filtersPanel = document.getElementById('filtersPanel');
  const genreFilter = document.getElementById('genreFilter');
  const yearFilter = document.getElementById('yearFilter');
  const statusFilter = document.getElementById('statusFilter');
  const clearFiltersBtn = document.getElementById('clearFiltersBtn');

  // Search input
  searchInput.addEventListener('input', (e) => {
    renderResults(e.target.value, filters);
  });

  // Filter toggle
  filterButton.addEventListener('click', () => {
    filtersPanel.style.display = filtersPanel.style.display === 'none' ? 'grid' : 'none';
  });

  // Filter changes
  genreFilter.addEventListener('change', (e) => {
    filters.genre = e.target.value;
    renderResults(searchInput.value, filters);
  });

  yearFilter.addEventListener('change', (e) => {
    filters.year = e.target.value;
    renderResults(searchInput.value, filters);
  });

  statusFilter.addEventListener('change', (e) => {
    filters.status = e.target.value;
    renderResults(searchInput.value, filters);
  });

  // Clear filters
  clearFiltersBtn.addEventListener('click', () => {
    filters = { genre: 'All', year: '', status: 'All' };
    genreFilter.value = 'All';
    yearFilter.value = '';
    statusFilter.value = 'All';
    renderResults(searchInput.value, filters);
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    initFilters();
    setupEventListeners();
  });
} else {
  initFilters();
  setupEventListeners();
}

