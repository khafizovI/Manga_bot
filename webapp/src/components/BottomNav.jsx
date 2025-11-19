import { Link, useLocation } from 'react-router-dom'
import { Home, Search, User } from 'lucide-react'
import './BottomNav.css'

const BottomNav = () => {
  const location = useLocation()

  const isActive = (path) => location.pathname === path

  return (
    <nav className="bottom-nav">
      <Link to="/" className={`nav-item ${isActive('/') ? 'active' : ''}`}>
        <Home size={24} />
        <span>Home</span>
      </Link>
      <Link to="/search" className={`nav-item ${isActive('/search') ? 'active' : ''}`}>
        <Search size={24} />
        <span>Search</span>
      </Link>
      <Link to="/profile" className={`nav-item ${isActive('/profile') ? 'active' : ''}`}>
        <User size={24} />
        <span>Profile</span>
      </Link>
    </nav>
  )
}

export default BottomNav

