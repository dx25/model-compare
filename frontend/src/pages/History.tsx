import { useState, useEffect } from 'react'
import { agentApi } from '../services/api'

interface Conversation {
  id: string
  title: string
  messages: any[]
}

export default function History() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selected, setSelected] = useState<Conversation | null>(null)

  useEffect(() => {
    loadHistory()
  }, [])

  const loadHistory = async () => {
    try {
      const response = await agentApi.getHistory()
      setConversations(response.data)
    } catch (error) {
      console.error('Failed to load history:', error)
    }
  }

  const handleDelete = async (id: string) => {
    try {
      await agentApi.deleteHistory(id)
      if (selected?.id === id) {
        setSelected(null)
      }
      loadHistory()
    } catch (error) {
      console.error('Failed to delete conversation:', error)
    }
  }

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">历史记录</h1>

      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-1">
          <div className="bg-white rounded-lg shadow">
            <div className="p-4 border-b">
              <h2 className="font-medium">对话列表</h2>
            </div>
            <ul className="divide-y divide-gray-200">
              {conversations.map((conv) => (
                <li
                  key={conv.id}
                  className={`p-4 cursor-pointer hover:bg-gray-50 ${
                    selected?.id === conv.id ? 'bg-indigo-50' : ''
                  }`}
                  onClick={() => setSelected(conv)}
                >
                  <div className="flex justify-between items-center">
                    <p className="font-medium">{conv.title || '未命名对话'}</p>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleDelete(conv.id)
                      }}
                      className="text-red-600 hover:text-red-900 text-sm"
                    >
                      删除
                    </button>
                  </div>
                </li>
              ))}
              {conversations.length === 0 && (
                <li className="p-4 text-gray-500">暂无历史记录</li>
              )}
            </ul>
          </div>
        </div>

        <div className="col-span-2">
          {selected ? (
            <div className="bg-white rounded-lg shadow">
              <div className="p-4 border-b">
                <h2 className="font-medium">{selected.title || '未命名对话'}</h2>
              </div>
              <div className="p-4 max-h-[600px] overflow-y-auto">
                {selected.messages.map((msg: any, index: number) => (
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
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              选择一个对话查看详情
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
