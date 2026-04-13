import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export const imageApi = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/images/upload', formData)
  },

  uploadBatch: (files) => {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))
    return api.post('/images/upload/batch', formData)
  },

  list: (params) => api.get('/images/', { params }),

  get: (id) => api.get(`/images/${id}`),

  delete: (id) => api.delete(`/images/${id}`)
}

export const searchApi = {
  semantic: (q, limit) => api.get('/search/semantic', { params: { q, limit } }),

  keyword: (q, limit) => api.get('/search/keyword', { params: { q, limit } }),

  hybrid: (q, limit) => api.get('/search/hybrid', { params: { q, limit } }),

  byTag: (tag, limit) => api.get(`/search/by-tag/${tag}`, { params: { limit } })
}

export const folderApi = {
  list: () => api.get('/folder/'),

  create: (data) => api.post('/folder/', data),

  sync: (folderId) => api.post('/folder/sync', null, { params: { folder_id: folderId } }),

  watch: (folderId) => api.post('/folder/watch', null, { params: { folder_id: folderId } }),

  unwatch: (folderId) => api.post('/folder/unwatch', null, { params: { folder_id: folderId } }),

  delete: (folderId) => api.delete(`/folder/${folderId}`)
}

export const crawlerApi = {
  start: (url, maxImages, outputDir) =>
    api.post('/crawler/start', { url, max_images: maxImages, output_dir: outputDir }),

  crawlSync: (url, maxImages, outputDir) =>
    api.post('/crawler/crawl-sync', { url, max_images: maxImages, output_dir: outputDir }),

  status: () => api.get('/crawler/status')
}

export default api
