import { useParams, useNavigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { ArrowLeft, ArrowRight, X, Lock } from 'lucide-react'
import { getMangaById } from '../data/mangaData.js'
import { useAuth } from '../context/AuthContext.jsx'
import './Reading.css'

const Reading = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const { isSubscribed } = useAuth()
  const manga = getMangaById(id)
  const [currentPage, setCurrentPage] = useState(1)
  const [pagesRead, setPagesRead] = useState(0)
  const MAX_FREE_PAGES = 5

  // Simulate manga pages (in real app, these would be actual page images)
  const totalPages = 20
  const pages = Array.from({ length: totalPages }, (_, i) => ({
    id: i + 1,
    image: `https://images.unsplash.com/photo-1578632767115-351597cf2477?w=800&h=1200&fit=crop&sig=${i}`
  }))

  useEffect(() => {
    // Load pages read from localStorage
    const saved = localStorage.getItem(`manga_${id}_pages`)
    if (saved) {
      setPagesRead(parseInt(saved))
    }
  }, [id])

  const handleNextPage = () => {
    if (!isSubscribed && pagesRead >= MAX_FREE_PAGES) {
      return
    }
    if (currentPage < totalPages) {
      const newPage = currentPage + 1
      setCurrentPage(newPage)
      if (newPage > pagesRead) {
        const newPagesRead = newPage
        setPagesRead(newPagesRead)
        localStorage.setItem(`manga_${id}_pages`, newPagesRead.toString())
      }
    }
  }

  const handlePrevPage = () => {
    if (currentPage > 1) {
      setCurrentPage(currentPage - 1)
    }
  }

  const canReadNext = () => {
    if (isSubscribed) return currentPage < totalPages
    return currentPage < totalPages && pagesRead < MAX_FREE_PAGES
  }

  const isPageLocked = () => {
    if (isSubscribed) return false
    return currentPage > MAX_FREE_PAGES
  }

  if (!manga) {
    return (
      <div className="reading-page">
        <div className="reading-container">
          <p>Manga not found</p>
          <button onClick={() => navigate('/')}>Go Home</button>
        </div>
      </div>
    )
  }

  return (
    <div className="reading-page">
      <div className="reading-header">
        <button className="close-btn" onClick={() => navigate(`/manga/${id}`)}>
          <X size={24} />
        </button>
        <h2>{manga.title}</h2>
        <div className="page-info">
          Page {currentPage} / {totalPages}
        </div>
      </div>

      <div className="reading-content">
        {isPageLocked() ? (
          <div className="locked-page">
            <Lock size={64} />
            <h2>Subscribe to Continue Reading</h2>
            <p>You've reached the free reading limit of {MAX_FREE_PAGES} pages.</p>
            <p>Subscribe now to read the full manga!</p>
            <button
              className="subscribe-cta-btn"
              onClick={() => navigate('/payment')}
            >
              Subscribe Now
            </button>
            <button
              className="back-btn"
              onClick={() => navigate(`/manga/${id}`)}
            >
              Back to Manga Details
            </button>
          </div>
        ) : (
          <div className="page-container">
            <img
              src={pages[currentPage - 1].image}
              alt={`Page ${currentPage}`}
              className="manga-page"
            />
            {!isSubscribed && pagesRead >= MAX_FREE_PAGES && currentPage === MAX_FREE_PAGES && (
              <div className="limit-warning">
                <p>You've read {MAX_FREE_PAGES} free pages. Subscribe to continue!</p>
              </div>
            )}
          </div>
        )}
      </div>

      {!isPageLocked() && (
        <div className="reading-controls">
          <button
            className="nav-btn"
            onClick={handlePrevPage}
            disabled={currentPage === 1}
          >
            <ArrowLeft size={24} />
            Previous
          </button>
          <div className="page-indicator">
            {currentPage} / {totalPages}
          </div>
          <button
            className="nav-btn"
            onClick={handleNextPage}
            disabled={!canReadNext()}
          >
            Next
            <ArrowRight size={24} />
          </button>
        </div>
      )}
    </div>
  )
}

export default Reading

