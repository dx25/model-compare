import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Model Compare</h1>
      <p className="text-gray-600">
        欢迎使用 Model Compare，一个 AI 模型对比工具。
      </p>
      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Link to="/config" className="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow">
          <h3 className="font-medium">配置 Provider</h3>
          <p className="text-sm text-gray-500 mt-2">添加和管理 AI Provider</p>
        </Link>
        <Link to="/eval-sets" className="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow">
          <h3 className="font-medium">管理评测集</h3>
          <p className="text-sm text-gray-500 mt-2">创建和管理评测用例</p>
        </Link>
        <Link to="/compare" className="bg-white p-6 rounded-lg shadow hover:shadow-md transition-shadow">
          <h3 className="font-medium">执行对比</h3>
          <p className="text-sm text-gray-500 mt-2">并排对比不同模型</p>
        </Link>
      </div>
    </div>
  )
}
