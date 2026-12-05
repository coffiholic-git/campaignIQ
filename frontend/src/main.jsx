import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, NavLink, Route, Routes } from 'react-router-dom'
import CampaignDetail from './pages/CampaignDetail'
import Campaigns from './pages/Campaigns'
import Customers from './pages/Customers'
import Dashboard from './pages/Dashboard'
import Studio from './pages/Studio'
import './styles.css'

function App() {
  return (
    <>
      <nav>
        <b>CampaignIQ</b>
        <NavLink to="/" end>Dashboard</NavLink>
        <NavLink to="/campaigns">Campaigns</NavLink>
        <NavLink to="/customers">Customers</NavLink>
        <NavLink to="/studio">Content studio</NavLink>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/campaigns" element={<Campaigns />} />
          <Route path="/campaigns/:id" element={<CampaignDetail />} />
          <Route path="/customers" element={<Customers />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  )
}

createRoot(document.getElementById('root')).render(
  <StrictMode><BrowserRouter><App /></BrowserRouter></StrictMode>,
)
