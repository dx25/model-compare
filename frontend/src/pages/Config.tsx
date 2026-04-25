import { useState, useEffect } from 'react'
import { providerApi } from '../services/api'
import { Provider } from '../types'

export default function Config() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [error, setError] = useState<string | null>(null)
  const [form, setForm] = useState({
    name: '',
    sdk_type: 'openai' as 'openai' | 'anthropic',
    base_url: '',
    api_key: '',
    models: [] as string[]
  })
  const [modelInput, setModelInput] = useState('')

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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await providerApi.create(form)
      setForm({ name: '', sdk_type: 'openai', base_url: '', api_key: '', models: [] })
      setError(null)
      loadProviders()
    } catch (err) {
      setError('创建 Provider 失败')
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await providerApi.delete(id)
      setError(null)
      loadProviders()
    } catch (err) {
      setError('删除 Provider 失败')
    }
  }

  const addModel = () => {
    if (modelInput.trim()) {
      setForm({ ...form, models: [...form.models, modelInput.trim()] })
      setModelInput('')
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Provider 配置</h1>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-md">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow mb-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">名称</label>
            <input
              type="text"
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">SDK 类型</label>
            <select
              value={form.sdk_type}
              onChange={(e) => setForm({ ...form, sdk_type: e.target.value as 'openai' | 'anthropic' })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            >
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Base URL</label>
            <input
              type="text"
              value={form.base_url}
              onChange={(e) => setForm({ ...form, base_url: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">API Key</label>
            <input
              type="password"
              value={form.api_key}
              onChange={(e) => setForm({ ...form, api_key: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
        </div>

        <div className="mt-4">
          <label className="block text-sm font-medium text-gray-700">模型</label>
          <div className="flex gap-2 mt-1">
            <input
              type="text"
              value={modelInput}
              onChange={(e) => setModelInput(e.target.value)}
              className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              placeholder="输入模型名称"
            />
            <button
              type="button"
              onClick={addModel}
              className="px-4 py-2 bg-gray-200 rounded-md hover:bg-gray-300"
            >
              添加
            </button>
          </div>
          <div className="flex flex-wrap gap-2 mt-2">
            {form.models.map((model, index) => (
              <span
                key={index}
                className="px-2 py-1 bg-indigo-100 text-indigo-700 rounded-md text-sm"
              >
                {model}
                <button
                  type="button"
                  onClick={() => setForm({ ...form, models: form.models.filter((_, i) => i !== index) })}
                  className="ml-1 text-indigo-500 hover:text-indigo-700"
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        </div>

        <button
          type="submit"
          className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
        >
          添加 Provider
        </button>
      </form>

      <div className="bg-white rounded-lg shadow">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">名称</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">SDK</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Base URL</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">模型</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">操作</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {providers.map((provider) => (
              <tr key={provider.id}>
                <td className="px-6 py-4 whitespace-nowrap">{provider.name}</td>
                <td className="px-6 py-4 whitespace-nowrap">{provider.sdk_type}</td>
                <td className="px-6 py-4 whitespace-nowrap">{provider.base_url}</td>
                <td className="px-6 py-4">{provider.models.join(', ')}</td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <button
                    onClick={() => handleDelete(provider.id)}
                    className="text-red-600 hover:text-red-900"
                  >
                    删除
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
