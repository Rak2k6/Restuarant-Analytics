import { useState } from 'react'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Inventory from './pages/Inventory'
import Predictions from './pages/Predictions'
import Recipes from './pages/Recipes'
import Settings from './pages/Settings'

function App() {
  const [activePage, setActivePage] = useState('dashboard')

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard': return <Dashboard />
      case 'inventory': return <Inventory />
      case 'predictions': return <Predictions />
      case 'recipes': return <Recipes />
      case 'settings': return <Settings />
      default: return <Dashboard />
    }
  }

  return (
    <Layout activePage={activePage} setActivePage={setActivePage}>
      {renderPage()}
    </Layout>
  )
}

export default App
