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

export interface CompareChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp?: string
  // assistant 专有字段
  provider_key?: string
  provider_id?: string
  model?: string
  latency_ms?: number
  token_usage?: { input_tokens: number; output_tokens: number }
}

export interface Conversation {
  id: string
  title: string
  messages: Message[]
}

export interface StreamingResult {
  providerKey: string
  providerId: string
  model: string
  text: string
  latencyMs: number | null
  tokenUsage: { input_tokens: number; output_tokens: number } | null
  done: boolean
  error: string | null
}

export interface CompareSession {
  id: string
  title: string | null
  prompt: string
  providers: [string, string][]
  results: {
    provider_id: string
    model: string
    response: string
    latency_ms: number
    token_usage: { input_tokens: number; output_tokens: number }
  }[]
  messages: CompareChatMessage[]
  created_at: string
  updated_at: string | null
}
