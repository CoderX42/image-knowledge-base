import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from 'antd'
import UploadPage from './pages/UploadPage'
import SearchPage from './pages/SearchPage'
import GalleryPage from './pages/GalleryPage'
import FolderPage from './pages/FolderPage'

const { Header, Content } = Layout

function App() {
  return (
    <BrowserRouter>
      <Layout style={{ minHeight: '100vh' }}>
        <Header style={{ background: '#001529', color: '#fff', display: 'flex', alignItems: 'center' }}>
          <h1 style={{ color: '#fff', margin: 0, fontSize: 20 }}>Image Knowledge Base</h1>
        </Header>
        <Content style={{ padding: '24px' }}>
          <Routes>
            <Route path="/" element={<Navigate to="/gallery" replace />} />
            <Route path="/upload" element={<UploadPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/gallery" element={<GalleryPage />} />
            <Route path="/folders" element={<FolderPage />} />
          </Routes>
        </Content>
      </Layout>
    </BrowserRouter>
  )
}

export default App
