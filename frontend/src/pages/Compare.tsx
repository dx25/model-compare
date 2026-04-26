import { useState, useEffect, useRef } from 'react'
import { providerApi, streamCompare, compareSessionApi } from '../services/api'
import { Provider, CompareSession, CompareChatMessage, StreamingResult } from '../types'

export default function Compare() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [selectedProviders, setSelectedProviders] = useState<[string, string][]>([])
  const [sessions, setSessions] = useState<CompareSession[]>([])
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)
  const [messages, setMessages] = useState<CompareChatMessage[]>([])
  const [inputPrompt, setInputPrompt] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [streamingResults, setStreamingResults] = useState<Record<string, StreamingResult>>({})
  const cancelRef = useRef<(() => void) | null>(null)
  const chatEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    loadProviders()
    loadSessions()
  }, [])

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingResults])

  const loadProviders = async () => {
    try {
      const res = await providerApi.list()
      setProviders(res.data)
    } catch {
      setError('加载 Provider 失败')
    }
  }

  const loadSessions = async () => {
    try {
      const res = await compareSessionApi.list()
      setSessions(res.data)
    } catch {
      setError('加载会话列表失败')
    }
  }

  const loadSession = async (sessionId: string) => {
    try {
      const res = await compareSessionApi.get(sessionId)
      const session = res.data as CompareSession
      setActiveSessionId(session.id)
      setMessages(session.messages || [])
      setSelectedProviders(session.providers)
      setStreamingResults({})
      setError(null)
    } catch {
      setError('加载会话失败')
    }
  }

  const handleNewSession = () => {
    setActiveSessionId(null)
    setMessages([])
    setSelectedProviders([])
    setStreamingResults({})
    setInputPrompt('')
    setError(null)
  }

  const handleDeleteSession = async (sessionId: string) => {
    try {
      await compareSessionApi.delete(sessionId)
      setSessions(prev => prev.filter(s => s.id !== sessionId))
      if (activeSessionId === sessionId) handleNewSession()
    } catch {
      setError('删除会话失败')
    }
  }

  const toggleProvider = (providerId: string, model: string) => {
    const key = `${providerId}:${model}`
    const exists = selectedProviders.find(([pid, m]) => `${pid}:${m}` === key)
    if (exists) {
      setSelectedProviders(selectedProviders.filter(([pid, m]) => `${pid}:${m}` !== key))
    } else {
      if (selectedProviders.length >= 2) {
        setError('最多选择 2 个 Provider 进行对比')
        return
      }
      setSelectedProviders([...selectedProviders, [providerId, model]])
    }
  }

  const handleSend = () => {
    if (!inputPrompt.trim() || selectedProviders.length === 0 || streaming) return

    const userMessage: CompareChatMessage = { role: 'user', content: inputPrompt.trim() }
    setMessages(prev => [...prev, userMessage])
    setInputPrompt('')
    setStreaming(true)
    setError(null)

    const initial: Record<string, StreamingResult> = {}
    for (const [pid, model] of selectedProviders) {
      const k = `${pid}:${model}`
      initial[k] = { providerKey: k, providerId: pid, model, text: '', latencyMs: null, tokenUsage: null, done: false, error: null }
    }
    setStreamingResults(initial)

    const cancel = streamCompare(
      selectedProviders,
      {
        onStart: (data) => {
          setStreamingResults(prev => ({ ...prev, [data.provider_key]: { ...prev[data.provider_key], providerId: data.provider_id, model: data.model } }))
        },
        onToken: (data) => {
          setStreamingResults(prev => {
            const cur = prev[data.provider_key]
            if (!cur) return prev
            return { ...prev, [data.provider_key]: { ...cur, text: cur.text + data.token } }
          })
        },
        onDone: (data) => {
          setStreamingResults(prev => ({
            ...prev,
            [data.provider_key]: { ...prev[data.provider_key], latencyMs: data.latency_ms, tokenUsage: data.token_usage, done: true, text: data.full_response || prev[data.provider_key]?.text || '' },
          }))
        },
        onError: (data) => {
          setStreamingResults(prev => ({ ...prev, [data.provider_key]: { ...prev[data.provider_key], error: data.error, done: true } }))
        },
        onComplete: (data) => {
          setStreaming(false)
          setStreamingResults(prev => {
            const newAssistantMessages: CompareChatMessage[] = selectedProviders.map(([pid, model]) => {
              const key = `${pid}:${model}`
              const r = prev[key]
              return {
                role: 'assistant' as const,
                content: r?.text || r?.error || '(空响应)',
                provider_key: key,
                provider_id: pid,
                model,
                latency_ms: r?.latencyMs ?? undefined,
                token_usage: r?.tokenUsage ?? undefined,
              }
            })
            setMessages(msgs => [...msgs, ...newAssistantMessages])
            return {}
          })
          loadSessions()
          if (data?.session_id) setActiveSessionId(data.session_id)
        },
      },
      { prompt: userMessage.content, session_id: activeSessionId || undefined }
    )
    cancelRef.current = cancel
  }

  const handleStop = () => {
    cancelRef.current?.()
    setStreaming(false)
  }

  const providerName = (id: string) => providers.find(p => p.id === id)?.name || id
  const isActiveSession = activeSessionId !== null
  const canSend = inputPrompt.trim().length > 0 && selectedProviders.length > 0 && !streaming

  return (
    <div className="flex flex-1 min-h-0 gap-3">
      {/* Left: Session List */}
      <div className="w-64 flex-shrink-0 bg-white rounded-lg shadow flex flex-col overflow-hidden">
        <div className="p-3 border-b border-gray-100 flex items-center justify-between">
          <span className="font-medium text-sm text-gray-700">历史会话</span>
          <button onClick={handleNewSession} className="px-2 py-1 text-xs bg-indigo-600 text-white rounded hover:bg-indigo-700">+ 新会话</button>
        </div>
        <div className="flex-1 overflow-y-auto">
          {sessions.length === 0 ? (
            <div className="p-4 text-center text-gray-400 text-sm">暂无会话</div>
          ) : sessions.map(session => (
            <div
              key={session.id}
              className={`group px-3 py-2.5 cursor-pointer hover:bg-gray-50 border-b border-gray-50 flex items-start justify-between gap-2 ${activeSessionId === session.id ? 'bg-indigo-50 border-l-2 border-l-indigo-500' : ''}`}
              onClick={() => loadSession(session.id)}
            >
              <div className="flex-1 min-w-0">
                <div className="text-sm font-medium text-gray-800 truncate">{session.title || session.prompt?.slice(0, 50) || 'Untitled'}</div>
                <div className="text-xs text-gray-400 mt-0.5">{session.created_at ? new Date(session.created_at).toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : ''}</div>
              </div>
              <button onClick={(e) => { e.stopPropagation(); handleDeleteSession(session.id) }} className="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 text-xs flex-shrink-0">删除</button>
            </div>
          ))}
        </div>
      </div>

      {/* Right: Chat Area */}
      <div className="flex-1 flex flex-col min-h-0 bg-white rounded-lg shadow overflow-hidden">
        {/* Provider Bar */}
        <div className="px-4 py-2.5 border-b border-gray-100 flex items-center gap-3 flex-shrink-0">
          <span className="text-xs text-gray-500 flex-shrink-0">Providers:</span>
          <div className="flex flex-wrap gap-x-4 gap-y-1 flex-1">
            {isActiveSession ? (
              selectedProviders.map(([pid, model]) => (
                <span key={`${pid}:${model}`} className="text-sm px-2 py-0.5 bg-gray-100 rounded">
                  <span className="font-medium">{providerName(pid)}</span>
                  <span className="text-gray-400 mx-0.5">/</span>
                  <span className="text-gray-500">{model}</span>
                </span>
              ))
            ) : (
              providers.map(provider => provider.models.map(model => {
                const key = `${provider.id}:${model}`
                return (
                  <label key={key} className="flex items-center gap-1.5 cursor-pointer">
                    <input type="checkbox" checked={selectedProviders.some(([pid, m]) => `${pid}:${m}` === key)} onChange={() => toggleProvider(provider.id, model)} className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500" />
                    <span className="text-sm"><span className="font-medium">{provider.name}</span><span className="text-gray-400 mx-0.5">/</span><span className="text-gray-500">{model}</span></span>
                  </label>
                )
              }))
            )}
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {error && <div className="p-2 bg-red-50 border border-red-200 text-red-700 rounded-md text-sm">{error}</div>}
          {messages.length === 0 && Object.keys(streamingResults).length === 0 ? (
            <div className="h-full flex items-center justify-center text-gray-400 text-sm">
              {isActiveSession ? '会话无消息' : '选择 Provider，输入 prompt 开始对比'}
            </div>
          ) : (
            <>
              {/* Render completed message turns */}
              {(() => {
                const turns: { user?: CompareChatMessage; assistants: CompareChatMessage[] }[] = []
                let currentTurn: { user?: CompareChatMessage; assistants: CompareChatMessage[] } = { assistants: [] }

                for (const msg of messages) {
                  if (msg.role === 'user') {
                    if (currentTurn.user || currentTurn.assistants.length > 0) {
                      turns.push(currentTurn)
                    }
                    currentTurn = { user: msg, assistants: [] }
                  } else if (msg.role === 'assistant') {
                    currentTurn.assistants.push(msg)
                  }
                }
                if (currentTurn.user || currentTurn.assistants.length > 0) {
                  turns.push(currentTurn)
                }

                return turns.map((turn, turnIdx) => (
                  <div key={turnIdx} className="space-y-3">
                    {turn.user && (
                      <div className="flex justify-end">
                        <div className="max-w-[70%] bg-indigo-600 text-white px-4 py-2.5 rounded-2xl rounded-br-md text-sm whitespace-pre-wrap">{turn.user.content}</div>
                      </div>
                    )}
                    {turn.assistants.length > 0 && (
                      <div className="grid grid-cols-2 gap-3">
                        {turn.assistants.map((msg, i) => (
                          <div key={i} className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                            <div className="flex justify-between items-center mb-2">
                              <span className="font-medium text-xs text-gray-600">{providerName(msg.provider_id || '')} / {msg.model}</span>
                              <div className="flex items-center gap-2 text-xs text-gray-400">
                                {msg.latency_ms && <span>{msg.latency_ms}ms</span>}
                                {msg.token_usage && <span>{msg.token_usage.input_tokens}↓ / {msg.token_usage.output_tokens}↑</span>}
                              </div>
                            </div>
                            <p className="text-sm whitespace-pre-wrap leading-relaxed text-gray-800">{msg.content}</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))
              })()}

              {/* Live streaming results (shown while streaming) */}
              {Object.keys(streamingResults).length > 0 && (
                <div className="space-y-3">
                  <div className="grid grid-cols-2 gap-3">
                    {selectedProviders.map(([pid, model]) => {
                      const key = `${pid}:${model}`
                      const r = streamingResults[key]
                      if (!r) return null
                      return (
                        <div key={key} className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                          <div className="flex justify-between items-center mb-2">
                            <span className="font-medium text-xs text-gray-600">{providerName(pid)} / {model}</span>
                            <div className="flex items-center gap-2 text-xs text-gray-400">
                              {r.latencyMs !== null && <span>{r.latencyMs}ms</span>}
                              {r.tokenUsage && <span>{r.tokenUsage.input_tokens}↓ / {r.tokenUsage.output_tokens}↑</span>}
                            </div>
                          </div>
                          {r.error ? <p className="text-sm text-red-600">{r.error}</p> : <p className="text-sm whitespace-pre-wrap leading-relaxed text-gray-800">{r.text || (r.done ? '(空响应)' : '生成中...')}</p>}
                        </div>
                      )
                    })}
                  </div>
                </div>
              )}
            </>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Input */}
        <div className="border-t border-gray-100 p-3 flex-shrink-0">
          <div className="flex gap-2">
            <textarea
              value={inputPrompt}
              onChange={(e) => setInputPrompt(e.target.value)}
              placeholder={isActiveSession ? '继续追问...' : '输入要对比的 prompt...'}
              rows={2}
              className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 text-sm resize-none"
              onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); handleSend() } }}
            />
            <div className="flex flex-col gap-2 flex-shrink-0">
              {streaming ? (
                <button onClick={handleStop} className="px-5 py-1.5 bg-red-600 text-white text-sm rounded-md hover:bg-red-700">停止</button>
              ) : (
                <button onClick={handleSend} disabled={!canSend} className="px-5 py-1.5 bg-indigo-600 text-white text-sm rounded-md hover:bg-indigo-700 disabled:bg-gray-400">发送</button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
