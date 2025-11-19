import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Search as SearchIcon, Filter, X } from 'lucide-react'
import { searchManga, genres } from '../data/mangaData.js'
import './Search.css'

const Search = () => {
  const [query, setQuery] = useState('')
  const [showFilters, setShowFilters] = useState(false)
  const [filters, setFilters] = useState({
    genre: 'All',
    year: '',
    status: 'All'
  })
  const [results, setResults] = useState([])

  const handleSearch = (searchQuery = query) => {
    const searchResults = searchManga(searchQuery, filters)
    setResults(searchResults)
  }

  const handleFilterChange = (key, value) => {
    const newFilters = { ...filters, [key]: value }
    setFilters(newFilters)
    handleSearchWithFilters(newFilters)
  }

  const handleSearchWithFilters = (newFilters) => {
    const searchResults = searchManga(query, newFilters)
    setResults(searchResults)
  }

  const clearFilters = () => {
    const clearedFilters = { genre: 'All', year: '', status: 'All' }
    setFilters(clearedFilters)
    handleSearchWithFilters(clearedFilters)
  }

  const years = Array.from({ length: 30 }, (_, i) => 2024 - i)

  return (
    <div className="search-page">
      <div className="search-header">
        <div className="search-bar-container">
          <div className="search-input-wrapper">
            <SearchIcon size={20} className="search-icon" />
            <input
              type="text"
              placeholder="Search manga..."
              value={query}
              onChange={(e) => {
                setQuery(e.target.value)
                handleSearch(e.target.value)
              }}
              className="search-input"
            />
          </div>
          <button
            className="filter-button"
            onClick={() => setShowFilters(!showFilters)}
          >
            <Filter size={20} />
          </button>
        </div>

        {showFilters && (
          <div className="filters-panel">
            <div className="filter-group">
              <label>Genre</label>
              <select
                value={filters.genre}
                onChange={(e) => handleFilterChange('genre', e.target.value)}
              >
                <option value="All">All Genres</option>
                {genres.map(genre => (
                  <option key={genre} value={genre}>{genre}</option>
                ))}
              </select>
            </div>

            <div className="filter-group">
              <label>Release Year</label>
              <select
                value={filters.year}
                onChange={(e) => handleFilterChange('year', e.target.value)}
              >
                <option value="">Any Year</option>
                {years.map(year => (
                  <option key={year} value={year}>{year}</option>
                ))}
              </select>
            </div>

            <div className="filter-group">
              <label>Status</label>
              <select
                value={filters.status}
                onChange={(e) => handleFilterChange('status', e.target.value)}
              >
                <option value="All">All Status</option>
                <option value="Ongoing">Ongoing</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

            <button className="clear-filters-btn" onClick={clearFilters}>
              <X size={16} />
              Clear Filters
            </button>
          </div>
        )}
      </div>

      <div className="search-results">
        {results.length > 0 ? (
          <>
            <h3 className="results-count">{results.length} results found</h3>
            <div className="results-grid">
              {results.map(manga => (
                <Link
                  key={manga.id}
                  to={`/manga/${manga.id}`}
                  className="manga-card"
                >
                  <div className="manga-cover">
                    <img src={manga.cover} alt={manga.title} />
                    <div className="manga-overlay">
                      <span className="manga-rating">⭐ {manga.rating}</span>
                    </div>
                  </div>
                  <div className="manga-info">
                    <h3>{manga.title}</h3>
                    <p className="manga-meta">
                      {manga.status} • {manga.chapters} chapters
                    </p>
                  </div>
                </Link>
              ))}
            </div>
          </>
        ) : query || filters.genre !== 'All' || filters.year || filters.status !== 'All' ? (
          <div className="no-results">
            <p>No manga found matching your search.</p>
          </div>
        ) : (
          <div className="search-placeholder">
            <SearchIcon size={64} />
            <p>Start typing to search for manga</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Search

