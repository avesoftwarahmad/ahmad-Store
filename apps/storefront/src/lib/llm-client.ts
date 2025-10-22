/**
 * LLM Client for Shoplite AI Assistant
 * Connects to the ngrok-exposed FLAN-T5 server
 */

export interface LLMResponse {
  answer: string
  sources: string[]
  confidence: 'high' | 'medium' | 'low'
  query: string
}

export interface LLMError {
  error: string
}

type PromptType = 
  | 'base_retrieval_prompt'
  | 'complex_multi_doc_prompt'
  | 'refusal_and_clarification_prompt'
  | 'short_customer_facing_snippet'

/**
 * Get the LLM endpoint URL from environment or use default
 */
function getLLMEndpoint(): string {
  // Check environment variable first (set in .env)
  const envEndpoint = import.meta.env.VITE_LLM_ENDPOINT
  if (envEndpoint) {
    return envEndpoint
  }

  // Fallback to localStorage (for dynamic ngrok URLs)
  const storedEndpoint = localStorage.getItem('llm_endpoint')
  if (storedEndpoint) {
    return storedEndpoint
  }

  // Default to local server
  return 'http://localhost:5050'
}

/**
 * Set the LLM endpoint URL (useful for updating ngrok URL)
 */
export function setLLMEndpoint(url: string): void {
  localStorage.setItem('llm_endpoint', url)
  console.log('LLM endpoint updated:', url)
}

/**
 * Query the LLM with a question
 */
export async function queryLLM(
  query: string,
  promptType: PromptType = 'base_retrieval_prompt'
): Promise<LLMResponse> {
  const endpoint = getLLMEndpoint()
  
  try {
    const response = await fetch(`${endpoint}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query,
        prompt_type: promptType,
      }),
    })

    if (!response.ok) {
      throw new Error(`LLM request failed with status ${response.status}`)
    }

    const data = await response.json()
    
    if ('error' in data) {
      throw new Error(data.error)
    }

    return data as LLMResponse
  } catch (error) {
    console.error('LLM query error:', error)
    
    // Return fallback response
    return {
      answer: "I'm sorry, I'm having trouble connecting to the assistant right now. Please try again later or contact support.",
      sources: [],
      confidence: 'low',
      query,
    }
  }
}

/**
 * Check if LLM server is healthy
 */
export async function checkLLMHealth(): Promise<boolean> {
  const endpoint = getLLMEndpoint()
  
  try {
    const response = await fetch(`${endpoint}/health`, {
      method: 'GET',
    })
    
    return response.ok
  } catch (error) {
    console.error('LLM health check failed:', error)
    return false
  }
}

/**
 * Get LLM server status
 */
export async function getLLMStatus(): Promise<{
  status: string
  model?: string
  docs_loaded?: number
  device?: string
} | null> {
  const endpoint = getLLMEndpoint()
  
  try {
    const response = await fetch(`${endpoint}/health`)
    
    if (!response.ok) {
      return null
    }
    
    return await response.json()
  } catch (error) {
    console.error('Failed to get LLM status:', error)
    return null
  }
}

/**
 * Quick ping to check if LLM is alive
 */
export async function pingLLM(): Promise<boolean> {
  const endpoint = getLLMEndpoint()
  
  try {
    const response = await fetch(`${endpoint}/ping`)
    return response.ok
  } catch (error) {
    return false
  }
}

// Export prompt types for type safety
export const PromptTypes = {
  BASE: 'base_retrieval_prompt' as const,
  COMPLEX: 'complex_multi_doc_prompt' as const,
  REFUSAL: 'refusal_and_clarification_prompt' as const,
  SHORT: 'short_customer_facing_snippet' as const,
}

