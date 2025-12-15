import axiosClient from './axiosClient'

export const queryAI = (payload) => axiosClient.post('/ai/query', payload)
