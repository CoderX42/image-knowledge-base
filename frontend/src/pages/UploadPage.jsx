import React, { useState } from 'react'
import { Upload, Button, message, Card, Row, Col, Image as AntImage } from 'antd'
import { UploadOutlined } from '@ant-design/icons'
import axios from 'axios'

const { Dragger } = Upload

function UploadPage() {
  const [uploading, setUploading] = useState(false)
  const [previewImages, setPreviewImages] = useState([])

  const handleUpload = async (file) => {
    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post('/api/images/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      message.success(`${file.name} uploaded successfully`)
      setPreviewImages(prev => [...prev, {
        id: response.data.image_id,
        filename: response.data.filename
      }])
    } catch (error) {
      message.error(`Failed to upload ${file.name}`)
    } finally {
      setUploading(false)
    }
    return false
  }

  return (
    <div>
      <Card title="Upload Images" style={{ marginBottom: 24 }}>
        <Dragger
          name="file"
          multiple
          beforeUpload={handleUpload}
          showUploadList={false}
          disabled={uploading}
        >
          <p className="ant-upload-drag-icon">
            <UploadOutlined />
          </p>
          <p className="ant-upload-text">Click or drag files to upload</p>
          <p className="ant-upload-hint">Support for single or bulk upload</p>
        </Dragger>
      </Card>

      {previewImages.length > 0 && (
        <Card title="Recently Uploaded">
          <Row gutter={[16, 16]}>
            {previewImages.map(img => (
              <Col key={img.id} xs={24} sm={12} md={8} lg={6}>
                <Card
                  hoverable
                  cover={<AntImage src={`/uploads/thumbnails/${img.id}.jpg`} fallback="/placeholder.png" />}
                >
                  <Card.Meta title={img.filename} />
                </Card>
              </Col>
            ))}
          </Row>
        </Card>
      )}
    </div>
  )
}

export default UploadPage
