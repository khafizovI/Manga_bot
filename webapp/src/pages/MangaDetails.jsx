import { useParams, Link, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { MoreVertical, Star } from 'lucide-react'
import { getMangaById } from '../data/mangaData.js'
import { useAuth } from '../context/AuthContext.jsx'
import './MangaDetails.css'

const MangaDetails = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const { isSubscribed } = useAuth()
  const manga = getMangaById(id)
  const [showMenu, setShowMenu] = useState(false)
  const [comments, setComments] = useState([
    { id: 1, user: "MangaFan123", text: "Amazing story! Can't wait for the next chapter!", rating: 5 },
    { id: 2, user: "AnimeLover", text: "The art style is incredible. Highly recommend!", rating: 5 }
  ])
  const [newComment, setNewComment] = useState('')

  if (!manga) {
    return <div className="manga-details">Manga not found</div>
  }

  const handleStartReading = () => {
    navigate(`/reading/${id}`)
  }

  const handleAddComment = (e) => {
    e.preventDefault()
    if (newComment.trim()) {
      setComments([...comments, {
        id: comments.length + 1,
        user: "You",
        text: newComment,
        rating: 5
      }])
      setNewComment('')
    }
  }

  return (
    <div className="manga-details">
      <div className="details-header">
        <div className="menu-container">
          <button 
            className="menu-button"
            onClick={() => setShowMenu(!showMenu)}
          >
            <MoreVertical size={24} />
          </button>
          {showMenu && (
            <div className="menu-dropdown">
              <div className="menu-item">
                <strong>Translated by:</strong>
                <p>{manga.translator}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="details-content">
        <div className="manga-cover-large">
          <img src={manga.cover} alt={manga.title} />
        </div>

        <div className="manga-title-section">
          <h1>{manga.title}</h1>
          <div className="manga-stats">
            <span className="stat">
              <Star size={16} fill="var(--accent)" color="var(--accent)" />
              {manga.rating}
            </span>
            <span className="stat">{manga.status}</span>
            <span className="stat">{manga.chapters} chapters</span>
          </div>
          <div className="manga-genres">
            {manga.genre.map(g => (
              <span key={g} className="genre-tag">{g}</span>
            ))}
          </div>
        </div>

        <div className="manga-description">
          <h2>Description</h2>
          <p>{manga.description}</p>
        </div>

        <div className="comments-section">
          <h2>Reviews & Comments</h2>
          <form onSubmit={handleAddComment} className="comment-form">
            <textarea
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              placeholder="Write your review..."
              rows="3"
            />
            <button type="submit" className="submit-comment-btn">
              Post Comment
            </button>
          </form>

          <div className="comments-list">
            {comments.map(comment => (
              <div key={comment.id} className="comment">
                <div className="comment-header">
                  <strong>{comment.user}</strong>
                  <div className="comment-rating">
                    {Array(comment.rating).fill(0).map((_, i) => (
                      <Star key={i} size={14} fill="var(--accent)" color="var(--accent)" />
                    ))}
                  </div>
                </div>
                <p>{comment.text}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <button 
        className="start-reading-btn"
        onClick={handleStartReading}
      >
        Start Reading
      </button>
    </div>
  )
}

export default MangaDetails

