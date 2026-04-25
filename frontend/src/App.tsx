import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import Config from './pages/Config'
import EvalSets from './pages/EvalSets'
import Compare from './pages/Compare'
import Agent from './pages/Agent'
import History from './pages/History'

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/config" element={<Config />} />
          <Route path="/eval-sets" element={<EvalSets />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/agent" element={<Agent />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App
