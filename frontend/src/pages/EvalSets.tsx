import { useState, useEffect } from 'react'
import { evalSetApi } from '../services/api'
import { EvalSet, EvalCase } from '../types'

export default function EvalSets() {
  const [evalSets, setEvalSets] = useState<EvalSet[]>([])
  const [selectedSet, setSelectedSet] = useState<string | null>(null)
  const [cases, setCases] = useState<EvalCase[]>([])
  const [form, setForm] = useState({ name: '', category: '', description: '' })
  const [caseForm, setCaseForm] = useState({ prompt: '', expected_output: '', tags: '' })

  useEffect(() => {
    loadEvalSets()
  }, [])

  useEffect(() => {
    if (selectedSet) {
      loadCases(selectedSet)
    }
  }, [selectedSet])

  const loadEvalSets = async () => {
    const response = await evalSetApi.list()
    setEvalSets(response.data)
  }

  const loadCases = async (evalSetId: string) => {
    const response = await evalSetApi.listCases(evalSetId)
    setCases(response.data)
  }

  const handleCreateSet = async (e: React.FormEvent) => {
    e.preventDefault()
    await evalSetApi.create(form)
    setForm({ name: '', category: '', description: '' })
    loadEvalSets()
  }

  const handleCreateCase = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedSet) return
    await evalSetApi.createCase(selectedSet, {
      prompt: caseForm.prompt,
      expected_output: caseForm.expected_output || null,
      tags: caseForm.tags.split(',').map(t => t.trim()).filter(Boolean)
    })
    setCaseForm({ prompt: '', expected_output: '', tags: '' })
    loadCases(selectedSet)
  }

  const handleDeleteSet = async (id: string) => {
    await evalSetApi.delete(id)
    if (selectedSet === id) {
      setSelectedSet(null)
      setCases([])
    }
    loadEvalSets()
  }

  const handleDeleteCase = async (caseId: string) => {
    await evalSetApi.deleteCase(caseId)
    if (selectedSet) {
      loadCases(selectedSet)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">评测集管理</h1>

      <form onSubmit={handleCreateSet} className="bg-white p-6 rounded-lg shadow mb-6">
        <h2 className="text-lg font-medium mb-4">创建评测集</h2>
        <div className="grid grid-cols-3 gap-4">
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
            <label className="block text-sm font-medium text-gray-700">分类</label>
            <input
              type="text"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">描述</label>
            <input
              type="text"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
            />
          </div>
        </div>
        <button
          type="submit"
          className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
        >
          创建
        </button>
      </form>

      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow">
            <div className="p-4 border-b">
              <h2 className="font-medium">评测集列表</h2>
            </div>
            <ul className="divide-y divide-gray-200">
              {evalSets.map((set) => (
                <li
                  key={set.id}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selectedSet === set.id ? 'bg-indigo-50' : ''
                  }`}
                  onClick={() => setSelectedSet(set.id)}
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <p className="font-medium">{set.name}</p>
                      <p className="text-sm text-gray-500">{set.category}</p>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDeleteSet(set.id)
                      }}
                      className="text-red-600 hover:text-red-900 text-sm"
                    >
                      删除
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="col-span-2">
          {selectedSet ? (
            <div className="bg-white rounded-lg shadow">
              <div className="p-4 border-b">
                <h2 className="font-medium">评测用例</h2>
              </div>

              <form onSubmit={handleCreateCase} className="p-4 border-b">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Prompt</label>
                    <textarea
                      value={caseForm.prompt}
                      onChange={(e) => setCaseForm({ ...caseForm, prompt: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                      rows={3}
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">期望输出（可选）</label>
                    <textarea
                      value={caseForm.expected_output}
                      onChange={(e) => setCaseForm({ ...caseForm, expected_output: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                      rows={3}
                    />
                    <label className="block text-sm font-medium text-gray-700 mt-2">标签（逗号分隔）</label>
                    <input
                      type="text"
                      value={caseForm.tags}
                      onChange={(e) => setCaseForm({ ...caseForm, tags: e.target.value })}
                      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500"
                    />
                  </div>
                </div>
                <button
                  type="submit"
                  className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700"
                >
                  添加用例
                </button>
              </form>

              <ul className="divide-y divide-gray-200">
                {cases.map((c) => (
                  <li key={c.id} className="p-4">
                    <div className="flex justify-between">
                      <div>
                        <p className="font-medium">{c.prompt}</p>
                        {c.expected_output && (
                          <p className="text-sm text-gray-500 mt-1">
                            期望: {c.expected_output}
                          </p>
                        )}
                        {c.tags.length > 0 && (
                          <div className="flex gap-1 mt-2">
                            {c.tags.map((tag) => (
                              <span
                                key={tag}
                                className="px-2 py-1 bg-gray-100 text-gray-700 rounded-md text-xs"
                              >
                                {tag}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                      <button
                        onClick={() => handleDeleteCase(c.id)}
                        className="text-red-600 hover:text-red-900 text-sm"
                      >
                        删除
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              请选择一个评测集
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
