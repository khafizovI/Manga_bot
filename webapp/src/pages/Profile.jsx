import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { User, LogIn, UserPlus, CreditCard, LogOut } from 'lucide-react'
import { useAuth } from '../context/AuthContext.jsx'
import './Profile.css'

const Profile = () => {
  const { user, subscription, login, logout, getDaysRemaining, isSubscribed } = useAuth()
  const navigate = useNavigate()
  const [loginForm, setLoginForm] = useState({ name: '', email: '' })
  const [showLogin, setShowLogin] = useState(false)

  const handleLogin = (e) => {
    e.preventDefault()
    if (loginForm.name && loginForm.email) {
      login({
        name: loginForm.name,
        email: loginForm.email,
        avatar: null
      })
      setShowLogin(false)
      setLoginForm({ name: '', email: '' })
    }
  }

  const handleSignUp = () => {
    if (loginForm.name && loginForm.email) {
      login({
        name: loginForm.name,
        email: loginForm.email,
        avatar: null
      })
      setShowLogin(false)
      setLoginForm({ name: '', email: '' })
    }
  }

  const handleSubscribe = () => {
    navigate('/payment')
  }

  return (
    <div className="profile-page">
      <div className="profile-container">
        <div className="profile-header">
          <div className="profile-avatar">
            {user ? (
              user.avatar ? (
                <img src={user.avatar} alt={user.name} />
              ) : (
                <User size={48} />
              )
            ) : (
              <User size={48} />
            )}
          </div>
          {user ? (
            <h1>{user.name}</h1>
          ) : (
            <h1>Guest User</h1>
          )}
        </div>

        {!user ? (
          <div className="auth-section">
            {!showLogin ? (
              <div className="auth-buttons">
                <button
                  className="auth-btn primary"
                  onClick={() => setShowLogin(true)}
                >
                  <LogIn size={20} />
                  Log In
                </button>
                <button
                  className="auth-btn secondary"
                  onClick={() => setShowLogin(true)}
                >
                  <UserPlus size={20} />
                  Sign Up
                </button>
              </div>
            ) : (
              <form className="login-form" onSubmit={handleLogin}>
                <input
                  type="text"
                  placeholder="Your Name"
                  value={loginForm.name}
                  onChange={(e) => setLoginForm({ ...loginForm, name: e.target.value })}
                  required
                />
                <input
                  type="email"
                  placeholder="Email"
                  value={loginForm.email}
                  onChange={(e) => setLoginForm({ ...loginForm, email: e.target.value })}
                  required
                />
                <div className="form-buttons">
                  <button type="submit" className="auth-btn primary">
                    <LogIn size={20} />
                    Log In
                  </button>
                  <button
                    type="button"
                    className="auth-btn secondary"
                    onClick={handleSignUp}
                  >
                    <UserPlus size={20} />
                    Sign Up
                  </button>
                </div>
                <button
                  type="button"
                  className="cancel-btn"
                  onClick={() => {
                    setShowLogin(false)
                    setLoginForm({ name: '', email: '' })
                  }}
                >
                  Cancel
                </button>
              </form>
            )}
          </div>
        ) : (
          <>
            <div className="subscription-section">
              <h2>Subscription Status</h2>
              {isSubscribed ? (
                <div className="subscription-active">
                  <div className="subscription-info">
                    <CreditCard size={24} />
                    <div>
                      <p className="subscription-status">Active Subscription</p>
                      <p className="subscription-days">
                        {getDaysRemaining()} days remaining
                      </p>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="subscription-inactive">
                  <p>No active subscription</p>
                  <p className="subscription-limit">
                    Limited to 5 pages per manga
                  </p>
                  <button
                    className="subscribe-btn"
                    onClick={handleSubscribe}
                  >
                    <CreditCard size={20} />
                    Subscribe Now
                  </button>
                </div>
              )}
            </div>

            <div className="profile-actions">
              <button className="action-btn" onClick={logout}>
                <LogOut size={20} />
                Log Out
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  )
}

export default Profile

