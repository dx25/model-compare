import axios from 'axios'
import { Provider, EvalSet, EvalCase, CompareResult } from '../types'

const api = axios.create({
  baseURL: '/api'
})

// Provider API
export const providerApi = {
  list: () => api.get<Provider[]>('/providers'),
  get: (id: string) => api.get<Provider>(`/providers/${id}`),
  create: (data: Omit<Provider, 'id'>) => api.post<Provider>('/providers', data),
  update: (id: string, data: Omit<Provider, 'id'>) => api.put<Provider>(`/providers/${id}`, data),
  delete: (id: string) => api.delete(`/providers/${id}`)
}

// EvalSet API
export const evalSetApi = {
  list: (category?: string) => api.get<EvalSet[]>('/eval-sets', { params: { category } }),
  get: (id: string) => api.get<EvalSet>(`/eval-sets/${id}`),
  create: (data: Omit<EvalSet, 'id'>) => api.post<EvalSet>('/eval-sets', data),
  delete: (id: string) => api.delete(`/eval-sets/${id}`),

  // Cases
  listCases: (evalSetId: string) => api.get<EvalCase[]>(`/eval-sets/${evalSetId}/cases`),
  createCase: (evalSetId: string, data: Omit<EvalCase, 'id' | 'eval_set_id'>) =>
    api.post<EvalCase>(`/eval-sets/${evalSetId}/cases`, data),
  deleteCase: (caseId: string) => api.delete(`/eval-cases/${caseId}`)
}

// Compare API
export const compareApi = {
  run: (caseId: string, providers: [string, string][]) =>
    api.post<CompareResult[]>('/compare', { case_id: caseId, providers }),
  getResults: (caseId: string) => api.get<CompareResult[]>(`/compare/results/${caseId}`)
}

// Agent API
export const agentApi = {
  chat: (providerId: string, model: string, message: string, history?: any[]) =>
    api.post<{ response: string }>('/agent/chat', { provider_id: providerId, model, message, history }),
  chain: (agents: [string, string][], message: string) =>
    api.post<{ response: string }>('/agent/chain', { agents, message }),
  saveConversation: (title: string, messages: any[]) =>
    api.post<any>('/agent/history', { title, messages }),
  getHistory: (limit?: number) =>
    api.get<any[]>('/agent/history', { params: { limit } }),
  getConversation: (id: string) =>
    api.get<any>(`/agent/history/${id}`),
  deleteHistory: (id: string) =>
    api.delete(`/agent/history/${id}`)
}
