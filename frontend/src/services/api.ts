import axios from 'axios'
import { Provider, EvalSet, EvalCase, CompareResult, CompareSession } from '../types'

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

// Compare Session History
export const compareSessionApi = {
  list: (limit?: number) => api.get<CompareSession[]>('/compare/sessions', { params: { limit } }),
  get: (id: string) => api.get<CompareSession>(`/compare/sessions/${id}`),
  delete: (id: string) => api.delete(`/compare/sessions/${id}`),
}

// Stream Compare (SSE, uses native fetch)
export function streamCompare(
  providers: [string, string][],
  callbacks: {
    onStart?: (data: { provider_key: string; provider_id: string; model: string }) => void
    onToken?: (data: { provider_key: string; token: string }) => void
    onDone?: (data: { provider_key: string; provider_id: string; model: string; latency_ms: number; token_usage: { input_tokens: number; output_tokens: number }; full_response: string }) => void
    onError?: (data: { provider_key: string; error: string }) => void
    onComplete?: (data: { session_id?: string }) => void
  },
  options?: { prompt?: string; case_id?: string; session_id?: string; signal?: AbortSignal }
): () => void {
  const controller = new AbortController()
  const signal = options?.signal ?? controller.signal

  ;(async () => {
    try {
      const res = await fetch('/api/compare/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          providers,
          prompt: options?.prompt,
          case_id: options?.case_id,
          session_id: options?.session_id,
        }),
        signal,
      })

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }))
        callbacks.onError?.({ provider_key: 'all', error: err.detail || 'Stream failed' })
        return
      }

      const reader = res.body!.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        let eventType = ''
        for (const line of lines) {
          if (line.startsWith('event: ')) {
            eventType = line.slice(7).trim()
          } else if (line.startsWith('data: ')) {
            const jsonStr = line.slice(6)
            try {
              const data = JSON.parse(jsonStr)
              switch (eventType) {
                case 'start': callbacks.onStart?.(data); break
                case 'token': callbacks.onToken?.(data); break
                case 'done': callbacks.onDone?.(data); break
                case 'error': callbacks.onError?.(data); break
                case 'complete': callbacks.onComplete?.(data); break
              }
            } catch {}
          }
        }
      }
    } catch (err: any) {
      if (err.name !== 'AbortError') {
        callbacks.onError?.({ provider_key: 'all', error: err.message || 'Stream error' })
      }
    }
  })()

  return () => controller.abort()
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
