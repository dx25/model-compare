import { useState, useEffect } from 'react'
import { providerApi, agentApi } from '../services/api'
import { Provider, Message } from '../types'

export default function Agent() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [selectedProvider, setSelectedProvider] = useState('')
  const [selectedModel, setSelectedModel] = useState('')
  const [selectedProviders, setSelectedProviders] = useState<[string, string][]>([])
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadProviders()
  }, [])

  const loadProviders = async () => {
    try {
      const response = await providerApi.list()
      setProviders(response.data)
      setError(null)
    } catch (err) {
      setError('加载 Provider 列表失败')
    }
  }

  const selectedProviderData = providers.find(p => p.id === selectedProvider)

  const toggleProvider = (providerId: string, model: string) => {
    const key = `${providerId}:${model}`
    const exists = selectedProviders.find(([pid, m]) => `${pid}:${m}` === key)
    if (exists) {
      setSelectedProviders(selectedProviders.filter(([pid, m]) => `${pid}:${m}` !== key))
    } else {
      setSelectedProviders([...selectedProviders, [providerId, model]])
    }
  }

  const handleSend = async () => {
    if (!input.trim() || !selectedProvider || !selectedModel) return

    const userMessage: Message = { role: 'user', content: input }
    const newMessages = [...messages, userMessage]
    setMessages(newMessages)
    setInput('')
    setLoading(true)

    try {
      const response = await agentApi.chat(
        selectedProvider,
        selectedModel,
        input,
        messages
      )
      const assistantMessage: Message = { role: 'assistant', content: response.data.response }
      const finalMessages = [...newMessages, assistantMessage]
      setMessages(finalMessages)
      setError(null)

      if (finalMessages.length === 2) {
        const title = input.slice(0, 50) + (input.length > 50 ? '...' : '')
        await agentApi.saveConversation(title, finalMessages)
      }
    } catch (err) {
      setMessages(messages)
      setError('发送消息失败')
    } finally {
      setLoading(false)
    }
  }

  const handleChainCall = async () => {
    if (!input.trim() || selectedProviders.length < 2) return

    const userMessage: Message = { role: 'user', content: input }
    const newMessages = [...messages, userMessage]
    setMessages(newMessages)
    setInput('')
    setLoading(true)

    try {
      const response = await agentApi.chain(selectedProviders, input)
      const assistantMessage: Message = { role: 'assistant', content: response.data.response }
      setMessages([...newMessages, assistantMessage])
      setError(null)
    } catch (err) {
      setMessages(messages)
      setError('链式调用失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Agent 对话</h1>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-md">
          {error}
        </div>
      )}

      <div className="grid grid-cols-4 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择模型</h2>

            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700">Provider</label>
              <select
                value={selectedProvider}
                onChange={(e) => {
                  setSelectedProvider(e.target.value)
                  setSelectedModel('')
                }}
                className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              >
                <option value="">请选择</option>
                {providers.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>

            {selectedProviderData && (
              <div>
                <label className="block text-sm font-medium text-gray-700">模型</label>
                <select
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                >
                  <option value="">请选择</option>
                  {selectedProviderData.models.map((m) => (
                    <option key={m} value={m}>{m}</option>
                  ))}
                </select>
              </div>
            )}

            <div className="mt-4 border-t pt-4">
              <h3 className="font-medium text-sm mb-2">链式调用（多选 Provider）</h3>
              {providers.map((provider) => (
                <div key={provider.id} className="mb-2">
                  <p className="text-xs font-medium text-gray-600">{provider.name}</p>
                  {provider.models.map((model) => (
                    <label key={model} className="flex items-center mt-1">
                      <input
                        type="checkbox"
                        checked={selectedProviders.some(
                          ([pid, m]) => pid === provider.id && m === model
                        )}
                        onChange={() => toggleProvider(provider.id, model)}
                        className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                      />
                      <span className="ml-2 text-xs">{model}</span>
                    </label>
                  ))}
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="col-span-3">
          <div className="bg-white rounded-lg shadow flex flex-col h-[600px]">
            <div className="p-4 border-b">
              <h2 className="font-medium">对话</h2>
            </div>

            <div className="flex-1 overflow-y-auto p-4">
              {messages.map((msg, index) => (
                <div
                  key={index}
                  className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}
                >
                  <div
                    className={`inline-block p-3 rounded-lg ${
                      msg.role === 'user'
                        ? 'bg-indigo-600 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}
                  >
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                </div>
              ))}
              {loading && (
                <div className="text-center text-gray-500">
                  思考中...
                </div>
              )}
            </div>

            <div className="p-4 border-t">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                  placeholder="输入消息..."
                  className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                  disabled={!selectedProvider || !selectedModel}
                />
                <button
                  onClick={handleSend}
                  disabled={loading || !selectedProvider || !selectedModel}
                  className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:bg-gray-400"
                >
                  发送
                </button>
                <button
                  onClick={handleChainCall}
                  disabled={loading || selectedProviders.length < 2}
                  className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:bg-gray-400"
                  title="需要至少选择 2 个 Provider/模型"
                >
                  链式调用
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
