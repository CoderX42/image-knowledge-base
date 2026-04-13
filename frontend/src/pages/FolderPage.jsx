import React, { useEffect, useState } from 'react'
import { Card, Table, Button, Modal, Form, Input, message, Tag, Space } from 'antd'
import axios from 'axios'

function FolderPage() {
  const [folders, setFolders] = useState([])
  const [loading, setLoading] = useState(true)
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchFolders()
  }, [])

  const fetchFolders = async () => {
    setLoading(true)
    try {
      const response = await axios.get('/api/folder/')
      setFolders(response.data)
    } catch (error) {
      console.error('Failed to fetch folders:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleAddFolder = async () => {
    try {
      const values = await form.validateFields()
      await axios.post('/api/folder/', values)
      message.success('Folder added')
      setModalVisible(false)
      form.resetFields()
      fetchFolders()
    } catch (error) {
      message.error('Failed to add folder')
    }
  }

  const handleSync = async (folderId) => {
    try {
      const response = await axios.post('/api/folder/sync', null, { params: { folder_id: folderId } })
      message.success(`Synced: ${response.data.processed} images processed`)
    } catch (error) {
      message.error('Sync failed')
    }
  }

  const handleWatch = async (folderId) => {
    try {
      await axios.post('/api/folder/watch', null, { params: { folder_id: folderId } })
      message.success('Watching for changes')
    } catch (error) {
      message.error('Failed to start watching')
    }
  }

  const handleDelete = async (folderId) => {
    try {
      await axios.delete(`/api/folder/${folderId}`)
      message.success('Folder removed')
      fetchFolders()
    } catch (error) {
      message.error('Failed to delete folder')
    }
  }

  const columns = [
    { title: 'Name', dataIndex: 'name', key: 'name' },
    { title: 'Path', dataIndex: 'path', key: 'path' },
    {
      title: 'Status',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active) => <Tag color={active ? 'green' : 'gray'}>{active ? 'Active' : 'Inactive'}</Tag>
    },
    {
      title: 'Last Scanned',
      dataIndex: 'last_scanned_at',
      key: 'last_scanned_at',
      render: (date) => date ? new Date(date).toLocaleString() : 'Never'
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button size="small" onClick={() => handleSync(record.id)}>Sync</Button>
          <Button size="small" type="primary" onClick={() => handleWatch(record.id)}>Watch</Button>
          <Button size="small" danger onClick={() => handleDelete(record.id)}>Delete</Button>
        </Space>
      )
    }
  ]

  return (
    <div>
      <Card
        title="Folder Management"
        extra={<Button type="primary" onClick={() => setModalVisible(true)}>Add Folder</Button>}
      >
        <Table columns={columns} dataSource={folders} rowKey="id" loading={loading} />
      </Card>

      <Modal
        title="Add Folder"
        open={modalVisible}
        onOk={handleAddFolder}
        onCancel={() => setModalVisible(false)}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="Folder Name" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="path" label="Folder Path" rules={[{ required: true }]}>
            <Input placeholder="/path/to/folder" />
          </Form.Item>
          <Form.Item name="scan_interval" label="Scan Interval (seconds)">
            <Input type="number" defaultValue={300} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default FolderPage
