import { useState, useEffect } from 'react'
import { providerApi, evalSetApi, compareApi } from '../services/api'
import { Provider, EvalSet, EvalCase, CompareResult } from '../types'

export default function Compare() {
  const [providers, setProviders] = useState<Provider[]>([])
  const [evalSets, setEvalSets] = useState<EvalSet[]>([])
  const [cases, setCases] = useState<EvalCase[]>([])
  const [selectedProviders, setSelectedProviders] = useState<[string, string][]>([])
  const [selectedCase, setSelectedCase] = useState<string | null>(null)
  const [results, setResults] = useState<CompareResult[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    loadData()
  }, [])

  useEffect(() => {
    if (selectedCase) {
      loadResults(selectedCase)
    }
  }, [selectedCase])

  const loadData = async () => {
    try {
      const [providersRes, evalSetsRes] = await Promise.all([
        providerApi.list(),
        evalSetApi.list()
      ])
      setProviders(providersRes.data)
      setEvalSets(evalSetsRes.data)
      setError(null)
    } catch (err) {
      setError('加载数据失败')
    }
  }

  const loadCases = async (evalSetId: string) => {
    try {
      const response = await evalSetApi.listCases(evalSetId)
      setCases(response.data)
      setError(null)
    } catch (err) {
      setError('加载评测用例失败')
    }
  }

  const loadResults = async (caseId: string) => {
    try {
      const response = await compareApi.getResults(caseId)
      setResults(response.data)
      setError(null)
    } catch (err) {
      setError('加载对比结果失败')
    }
  }

  const toggleProvider = (providerId: string, model: string) => {
    const key = `${providerId}:${model}`
    const exists = selectedProviders.find(([pid, m]) => `${pid}:${m}` === key)
    if (exists) {
      setSelectedProviders(selectedProviders.filter(([pid, m]) => `${pid}:${m}` !== key))
    } else {
      setSelectedProviders([...selectedProviders, [providerId, model]])
    }
  }

  const handleCompare = async () => {
    if (!selectedCase || selectedProviders.length === 0) return
    setLoading(true)
    try {
      const response = await compareApi.run(selectedCase, selectedProviders)
      setResults(response.data)
      setError(null)
    } catch (err) {
      setError('执行对比失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">模型对比</h1>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-md">
          {error}
        </div>
      )}

      <div className="grid grid-cols-4 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择 Provider 和模型</h2>
            {providers.map((provider) => (
              <div key={provider.id} className="mb-4">
                <p className="font-medium text-sm">{provider.name}</p>
                {provider.models.map((model) => (
                  <label key={model} className="flex items-center mt-2">
                    <input
                      type="checkbox"
                      checked={selectedProviders.some(
                        ([pid, m]) => pid === provider.id && m === model
                      )}
                      onChange={() => toggleProvider(provider.id, model)}
                      className="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
                    />
                    <span className="ml-2 text-sm">{model}</span>
                  </label>
                ))}
              </div>
            ))}
          </div>
        </div>

        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow p-4">
            <h2 className="font-medium mb-4">选择评测集</h2>
            <select
              onChange={(e) => loadCases(e.target.value)}
              className="w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            >
              <option value="">请选择</option>
              {evalSets.map((set) => (
                <option key={set.id} value={set.id}>{set.name}</option>
              ))}
            </select>

            <div className="mt-4">
              <h3 className="font-medium text-sm mb-2">评测用例</h3>
              <ul className="divide-y divide-gray-200">
                {cases.map((c) => (
                  <li
                    key={c.id}
                    className={`py-2 cursor-pointer hover:bg-gray-50 ${
                      selectedCase === c.id ? 'bg-indigo-50' : ''
                    }`}
                    onClick={() => setSelectedCase(c.id)}
                  >
                    <p className="text-sm">{c.prompt}</p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        <div className="col-span-2">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-medium">对比结果</h2>
              <button
                onClick={handleCompare}
                disabled={loading || !selectedCase || selectedProviders.length === 0}
                className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 disabled:bg-gray-400"
              >
                {loading ? '对比中...' : '执行对比'}
              </button>
            </div>

            {results.length > 0 ? (
              <div className="grid grid-cols-2 gap-4">
                {results.map((result, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="font-medium text-sm">
                        {providers.find(p => p.id === result.provider_id)?.name} - {result.model}
                      </span>
                      <span className="text-sm text-gray-500">
                        {result.latency_ms}ms
                      </span>
                    </div>
                    <p className="text-sm whitespace-pre-wrap">{result.response}</p>
                    <div className="mt-2 text-xs text-gray-500">
                      Token: {result.token_usage.input_tokens} in / {result.token_usage.output_tokens} out
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-gray-500 py-8">
                {selectedCase ? '点击"执行对比"开始' : '请先选择评测用例'}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
