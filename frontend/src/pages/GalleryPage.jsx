import React, { useEffect, useState } from 'react'
import { Card, Row, Col, Image as AntImage, Tag, Spin, Select } from 'antd'
import axios from 'axios'

function GalleryPage() {
  const [images, setImages] = useState([])
  const [loading, setLoading] = useState(true)
  const [sourceType, setSourceType] = useState(null)

  useEffect(() => {
    fetchImages()
  }, [sourceType])

  const fetchImages = async () => {
    setLoading(true)
    try {
      const params = sourceType ? { source_type: sourceType } : {}
      const response = await axios.get('/api/images/', { params })
      setImages(response.data)
    } catch (error) {
      console.error('Failed to fetch images:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <Card
        title="Image Gallery"
        extra={
          <Select
            placeholder="Filter by source"
            allowClear
            style={{ width: 200 }}
            onChange={setSourceType}
          >
            <Select.Option value="upload">Upload</Select.Option>
            <Select.Option value="folder">Folder</Select.Option>
            <Select.Option value="crawler">Crawler</Select.Option>
          </Select>
        }
      >
        {loading ? (
          <div style={{ textAlign: 'center', padding: 48 }}>
            <Spin size="large" />
          </div>
        ) : (
          <Row gutter={[16, 16]}>
            {images.map(img => (
              <Col key={img.id} xs={24} sm={12} md={8} lg={6}>
                <Card
                  hoverable
                  cover={
                    <div style={{ height: 200, overflow: 'hidden' }}>
                      <AntImage
                        src={img.thumbnail_path || `/uploads/thumbnails/${img.id}.jpg`}
                        fallback="/placeholder.png"
                        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                      />
                    </div>
                  }
                >
                  <Card.Meta
                    title={img.filename}
                    description={
                      <div>
                        {img.ai_tags && img.ai_tags.slice(0, 3).map(tag => (
                          <Tag key={tag} color="blue">{tag}</Tag>
                        ))}
                      </div>
                    }
                  />
                </Card>
              </Col>
            ))}
          </Row>
        )}

        {!loading && images.length === 0 && (
          <div style={{ textAlign: 'center', color: '#999', padding: 48 }}>
            No images found