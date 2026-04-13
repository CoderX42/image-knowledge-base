import React, { useState } from 'react'
import { Input, Card, Row, Col, Image as AntImage, Spin, Tag, Tabs } from 'antd'
import axios from 'axios'

const { Search } = Input

function SearchPage() {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [searchType, setSearchType] = useState('semantic')

  const handleSearch = async (value) => {
    setQuery(value)
    setLoading(true)
    try {
      const endpoint = searchType === 'hybrid' ? '/api/search/hybrid' : `/api/search/${searchType}`
      const response = await axios.get(endpoint, { params: { q: value } })
      setResults(response.data.results || [])
    } catch (error) {
      console.error('Search error:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <Card style={{ marginBottom: 24 }}>
        <Search
          placeholder="Search images by keywords, tags, or description..."
          enterButton="Search"
          size="large"
          onSearch={handleSearch}
          loading={loading}
        />
        <Tabs
          activeKey={searchType}
          onChange={setSearchType}
          items={[
            { key: 'semantic', label: 'Semantic Search' },
            { key: 'keyword', label: 'Keyword Search' },
            { key: 'hybrid', label: 'Hybrid Search' }
          ]}
          style={{ marginTop: 16 }}
        />
      </Card>

      {loading ? (
        <div style={{ textAlign: 'center', padding: 48 }}>
          <Spin size="large" />
        </div>
      ) : (
        <Row gutter={[16, 16]}>
          {results.map(result => (
            <Col key={result.id} xs={24} sm={12} md={8} lg={6}>
              <Card
                hoverable
                cover={
                  <div style={{ height: 200, overflow: 'hidden' }}>
                    <AntImage
                      src={result.thumbnail_path || `/uploads/thumbnails/${result.id}.jpg`}
                      fallback="/placeholder.png"
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    />
                  </div>
                }
              >
                <Card.Meta
                  title={result.filename}
                  description={
                    <div>
                      {result.ai_tags && result.ai_tags.slice(0, 3).map(tag => (
                        <Tag key={tag} color="blue">{tag}</Tag>
                      ))}
                      {result.score && <div style={{ marginTop: 8 }}>Score: {result.score.toFixed(3)}</div>}
                      {result.match_type && <Tag color="green">{result.match_type}</Tag>}
                    </div>
                  }
                />
              </Card>
            </Col>
          ))}
        </Row>
      )}

      {!loading && results.length === 0 && query && (
        <Card style={{ textAlign: 'center', color: '#999' }}>
          No images found for "{query}"
        </Card>
      )}
    </div>
  )
}

export default SearchPage
