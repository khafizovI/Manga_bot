import { getMangaById } from './data.js';
import { updateUserAvatar } from './auth.js';

updateUserAvatar();

function getUrlParams() {
  const params = new URLSearchParams(window.location.search);
  return {
    id: params.get('id')
  };
}

function renderMangaDetails() {
  const { id } = getUrlParams();
  if (!id) {
    document.getElementById('mangaDetails').innerHTML = '<p>Manga not found</p>';
    return;
  }

  const manga = getMangaById(id);
  if (!manga) {
    document.getElementById('mangaDetails').innerHTML = '<p>Manga not found</p>';
    return;
  }

  const detailsEl = document.getElementById('mangaDetails');
  const startBtn = document.getElementById('startReadingBtn');

  // Load comments from localStorage
  const comments = JSON.parse(localStorage.getItem(`manga_${id}_comments`) || '[]');
  if (comments.length === 0) {
    comments.push(
      { id: 1, user: "MangaFan123", text: "Amazing story! Can't wait for the next chapter!", rating: 5 },
      { id: 2, user: "AnimeLover", text: "The art style is incredible. Highly recommend!", rating: 5 }
    );
  }

  detailsEl.innerHTML = `
    <div class="details-header">
      <div class="menu-container">
        <button class="menu-button" id="menuButton">
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="1"></circle>
            <circle cx="12" cy="5" r="1"></circle>
            <circle cx="12" cy="19" r="1"></circle>
          </svg>
        </button>
        <div class="menu-dropdown" id="menuDropdown" style="display: none;">
          <div class="menu-item">
            <strong>Translated by:</strong>
            <p>${manga.translator}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="details-content">
      <div class="manga-cover-large">
        <img src="${manga.cover}" alt="${manga.title}" />
      </div>

      <div class="manga-title-section">
        <h1>${manga.title}</h1>
        <div class="manga-stats">
          <span class="stat">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="var(--accent)" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
            </svg>
            ${manga.rating}
          </span>
          <span class="stat">${manga.status}</span>
          <span class="stat">${manga.chapters} chapters</span>
        </div>
        <div class="manga-genres">
          ${manga.genre.map(g => `<span class="genre-tag">${g}</span>`).join('')}
        </div>
      </div>

      <div class="manga-description">
        <h2>Description</h2>
        <p>${manga.description}</p>
      </div>

      <div class="comments-section">
        <h2>Reviews & Comments</h2>
        <form class="comment-form" id="commentForm">
          <textarea id="commentText" placeholder="Write your review..." rows="3"></textarea>
          <button type="submit" class="submit-comment-btn">Post Comment</button>
        </form>

        <div class="comments-list" id="commentsList">
          ${comments.map(comment => `
            <div class="comment">
              <div class="comment-header">
                <strong>${comment.user}</strong>
                <div class="comment-rating">
                  ${Array(comment.rating).fill(0).map(() => `
                    <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="var(--accent)" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                    </svg>
                  `).join('')}
                </div>
              </div>
              <p>${comment.text}</p>
            </div>
          `).join('')}
        </div>
      </div>
    </div>
  `;

  startBtn.style.display = 'block';
  startBtn.onclick = () => {
    window.location.href = `reading.html?id=${id}`;
  };

  // Menu toggle
  const menuButton = document.getElementById('menuButton');
  const menuDropdown = document.getElementById('menuDropdown');
  menuButton.onclick = () => {
    menuDropdown.style.display = menuDropdown.style.display === 'none' ? 'block' : 'none';
  };

  // Comment form
  const commentForm = document.getElementById('commentForm');
  commentForm.onsubmit = (e) => {
    e.preventDefault();
    const text = document.getElementById('commentText').value.trim();
    if (text) {
      const newComment = {
        id: comments.length + 1,
        user: "You",
        text: text,
        rating: 5
      };
      comments.push(newComment);
      localStorage.setItem(`manga_${id}_comments`, JSON.stringify(comments));
      renderMangaDetails(); // Re-render to show new comment
    }
  };
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', renderMangaDetails);
} else {
  renderMangaDetails();
}

