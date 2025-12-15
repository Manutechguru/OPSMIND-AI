import axiosClient from './axiosClient'

export const uploadDocument = (formData) => axiosClient.post('/documents/upload', formData)
export const listDocuments = () => axiosClient.get('/documents')
