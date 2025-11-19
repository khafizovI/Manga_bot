import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import { User } from 'lucide-react'
import './Header.css'

const Header = () => {
  const { user } = useAuth()

  return (
    <header className="header">
      <Link to="/" className="logo">
        <span className="logo-text">📚 MangaHub</span>
      </Link>
      <Link to="/profile" className="avatar-link">
        {user ? (
          <div className="avatar">
            {user.avatar ? (
              <img src={user.avatar} alt={user.name} />
            ) : (
              <User size={24} />
            )}
          </div>
        ) : (
          <div className="avatar">
            <User size={24} />
          </div>
        )}
      </Link>
    </header>
  )
}

export default Header

