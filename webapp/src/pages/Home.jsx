import { Link } from 'react-router-dom'
import { mangaList } from '../data/mangaData.js'
import './Home.css'

const Home = () => {
  return (
    <div className="home">
      <div className="home-header">
        <h1>Discover Your Next Adventure</h1>
        <p>Explore our collection of amazing manga</p>
      </div>
      
      <div className="manga-grid">
        {mangaList.map(manga => (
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
    </div>
  )
}

export default Home

