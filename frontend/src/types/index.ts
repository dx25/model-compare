export interface Provider {
  id: string
  name: string
  sdk_type: 'openai' | 'anthropic'
  base_url: string
  api_key: string
  models: string[]
}

export interface EvalSet {
  id: string
  name: string
  description: string
  category: string
}

export interface EvalCase {
  id: string
  eval_set_id: string
  prompt: string
  expected_output: string | null
  tags: string[]
}

export interface CompareResult {
  case_id: string
  provider_id: string
  model: string
  response: string
  latency_ms: number
  token_usage: {
    input_tokens: number
    output_tokens: number
  }
}

export interface Message {
  role: 'user' | 'assistant'
  content: string
}

export interface Conversation {
  id: string
  title: string
  messages: Message[]
}
