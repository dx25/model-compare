import { Link, useLocation } from 'react-router-dom'

const navigation = [
  { name: '首页', href: '/' },
  { name: '配置', href: '/config' },
  { name: '评测集', href: '/eval-sets' },
  { name: '对比', href: '/compare' },
  { name: 'Agent', href: '/agent' },
  { name: '历史', href: '/history' },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()

  return (
    <div className="min-h-screen">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center">
              <Link to="/" className="text-xl font-bold text-indigo-600">
                Model Compare
              </Link>
            </div>
            <div className="flex space-x-4">
              {navigation.map((item) => (
                <Link
                  key={item.href}
                  to={item.href}
                  className={`px-3 py-2 rounded-md text-sm font-medium ${
                    location.pathname === item.href
                      ? 'bg-indigo-100 text-indigo-700'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  {item.name}
                </Link>
              ))}
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto py-6 px-4">
        {children}
      </main>
    </div>
  )
}
