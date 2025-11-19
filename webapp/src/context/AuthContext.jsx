import { createContext, useContext, useState, useEffect } from 'react'

const AuthContext = createContext()

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [subscription, setSubscription] = useState(null)

  useEffect(() => {
    // Load user from localStorage
    const savedUser = localStorage.getItem('manga_user')
    const savedSubscription = localStorage.getItem('manga_subscription')
    
    if (savedUser) {
      setUser(JSON.parse(savedUser))
    }
    if (savedSubscription) {
      const sub = JSON.parse(savedSubscription)
      setSubscription(sub)
      // Check if subscription is expired
      if (new Date(sub.expiresAt) < new Date()) {
        setSubscription(null)
        localStorage.removeItem('manga_subscription')
      }
    }
  }, [])

  const login = (userData) => {
    setUser(userData)
    localStorage.setItem('manga_user', JSON.stringify(userData))
  }

  const logout = () => {
    setUser(null)
    setSubscription(null)
    localStorage.removeItem('manga_user')
    localStorage.removeItem('manga_subscription')
  }

  const setActiveSubscription = (subData) => {
    setSubscription(subData)
    localStorage.setItem('manga_subscription', JSON.stringify(subData))
  }

  const getDaysRemaining = () => {
    if (!subscription) return 0
    const expires = new Date(subscription.expiresAt)
    const now = new Date()
    const diff = expires - now
    return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)))
  }

  return (
    <AuthContext.Provider value={{
      user,
      subscription,
      login,
      logout,
      setActiveSubscription,
      getDaysRemaining,
      isSubscribed: subscription !== null && new Date(subscription.expiresAt) > new Date()
    }}>
      {children}
    </AuthContext.Provider>
  )
}

