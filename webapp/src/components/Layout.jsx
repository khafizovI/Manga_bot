import Header from './Header.jsx'
import BottomNav from './BottomNav.jsx'

const Layout = ({ children }) => {
  return (
    <div style={{ 
      minHeight: '100vh', 
      paddingBottom: '80px',
      background: 'var(--bg-primary)'
    }}>
      <Header />
      <main style={{ paddingTop: '70px' }}>
        {children}
      </main>
      <BottomNav />
    </div>
  )
}

export default Layout

