/**
 * EXAMPLE: How to integrate the LLM client with your Support Assistant
 * 
 * This file shows different ways to use the ngrok-exposed LLM server
 * in your frontend components.
 */

import React, { useState } from 'react'
import { queryLLM, checkLLMHealth, getLLMStatus, setLLMEndpoint, PromptTypes } from './src/lib/llm-client'

// ============================================================
// EXAMPLE 1: Simple LLM Query Button
// ============================================================
export const SimpleLLMQuery: React.FC = () => {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)

  const handleAsk = async () => {
    setLoading(true)
    try {
      const response = await queryLLM(question, PromptTypes.SHORT)
      setAnswer(response.answer)
      console.log('Sources:', response.sources)
      console.log('Confidence:', response.confidence)
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask a question..."
      />
      <button onClick={handleAsk} disabled={loading}>
        {loading ? 'Asking...' : 'Ask AI'}
      </button>
      {answer && <p>{answer}</p>}
    </div>
  )
}

// ============================================================
// EXAMPLE 2: Enhanced Support Assistant with LLM
// ============================================================
interface Message {
  id: string
  text: string
  sender: 'user' | 'assistant'
  timestamp: Date
  sources?: string[]
  confidence?: string
}

export const LLMSupportAssistant: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([{
    id: '1',
    text: "Hello! I'm your AI assistant powered by FLAN-T5. How can I help you today?",
    sender: 'assistant',
    timestamp: new Date()
  }])
  const [inputText, setInputText] = useState('')
  const [isTyping, setIsTyping] = useState(false)

  const handleSend = async () => {
    if (!inputText.trim()) return

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      text: inputText,
      sender: 'user',
      timestamp: new Date()
    }
    setMessages((prev) => [...prev, userMessage])
    setInputText('')
    setIsTyping(true)

    try {
      // Query the LLM
      const response = await queryLLM(inputText, PromptTypes.BASE)

      // Add assistant message
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: response.answer,
        sender: 'assistant',
        timestamp: new Date(),
        sources: response.sources,
        confidence: response.confidence
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      console.error('Failed to get LLM response:', error)
      setMessages((prev) => [...prev, {
        id: (Date.now() + 1).toString(),
        text: "I'm sorry, I'm having trouble processing your request. Please try again.",
        sender: 'assistant',
        timestamp: new Date()
      }])
    } finally {
      setIsTyping(false)
    }
  }

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg) => (
          <div key={msg.id} className={`message ${msg.sender}`}>
            <p>{msg.text}</p>
            {msg.sources && msg.sources.length > 0 && (
              <div className="sources">
                <small>Sources: {msg.sources.join(', ')}</small>
              </div>
            )}
            {msg.confidence && (
              <div className="confidence">
                <small>Confidence: {msg.confidence}</small>
              </div>
            )}
          </div>
        ))}
        {isTyping && <div className="typing">AI is thinking...</div>}
      </div>
      
      <div className="input-area">
        <input
          type="text"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Type your message..."
          disabled={isTyping}
        />
        <button onClick={handleSend} disabled={isTyping || !inputText.trim()}>
          Send
        </button>
      </div>
    </div>
  )
}

// ============================================================
// EXAMPLE 3: LLM Health Status Component
// ============================================================
export const LLMHealthStatus: React.FC = () => {
  const [status, setStatus] = useState<any>(null)
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null)

  const checkStatus = async () => {
    const healthy = await checkLLMHealth()
    setIsHealthy(healthy)

    if (healthy) {
      const statusInfo = await getLLMStatus()
      setStatus(statusInfo)
    }
  }

  React.useEffect(() => {
    checkStatus()
    // Check every 30 seconds
    const interval = setInterval(checkStatus, 30000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="llm-status">
      <h4>LLM Server Status</h4>
      {isHealthy === null ? (
        <p>Checking...</p>
      ) : isHealthy ? (
        <div>
          <p style={{ color: 'green' }}>✅ Connected</p>
          {status && (
            <div>
              <p>Model: {status.model}</p>
              <p>Documents: {status.docs_loaded}</p>
              <p>Device: {status.device}</p>
            </div>
          )}
        </div>
      ) : (
        <p style={{ color: 'red' }}>❌ Disconnected</p>
      )}
    </div>
  )
}

// ============================================================
// EXAMPLE 4: Settings Component to Update Ngrok URL
// ============================================================
export const LLMSettings: React.FC = () => {
  const [newEndpoint, setNewEndpoint] = useState('')

  const handleUpdateEndpoint = () => {
    if (newEndpoint.trim()) {
      setLLMEndpoint(newEndpoint)
      alert('LLM endpoint updated! The new URL will be used for all requests.')
    }
  }

  return (
    <div className="llm-settings">
      <h4>LLM Server Settings</h4>
      <p>When you restart ngrok, update the endpoint URL here:</p>
      <input
        type="text"
        value={newEndpoint}
        onChange={(e) => setNewEndpoint(e.target.value)}
        placeholder="https://abc123.ngrok.io"
        style={{ width: '100%', marginBottom: '0.5rem' }}
      />
      <button onClick={handleUpdateEndpoint}>
        Update Endpoint
      </button>
    </div>
  )
}

// ============================================================
// EXAMPLE 5: Different Prompt Types
// ============================================================
export const PromptTypeExample: React.FC = () => {
  const [question, setQuestion] = useState('How do I register as a seller?')
  const [responses, setResponses] = useState<any>({})

  const testAllPromptTypes = async () => {
    setResponses({})
    
    // Test each prompt type
    const types = [
      { key: 'base', type: PromptTypes.BASE, name: 'Base Retrieval' },
      { key: 'complex', type: PromptTypes.COMPLEX, name: 'Complex Multi-Doc' },
      { key: 'short', type: PromptTypes.SHORT, name: 'Short Snippet' },
    ]

    for (const { key, type, name } of types) {
      const response = await queryLLM(question, type)
      setResponses((prev: any) => ({
        ...prev,
        [key]: { name, ...response }
      }))
    }
  }

  return (
    <div>
      <h4>Compare Prompt Types</h4>
      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask a question..."
        style={{ width: '100%', marginBottom: '1rem' }}
      />
      <button onClick={testAllPromptTypes}>Test All Prompt Types</button>

      <div style={{ marginTop: '1rem' }}>
        {Object.entries(responses).map(([key, data]: [string, any]) => (
          <div key={key} style={{ marginBottom: '1rem', padding: '1rem', border: '1px solid #ddd' }}>
            <h5>{data.name}</h5>
            <p>{data.answer}</p>
            <small>Confidence: {data.confidence}</small>
          </div>
        ))}
      </div>
    </div>
  )
}

// ============================================================
// EXAMPLE 6: Using LLM in Existing Support Assistant
// ============================================================
/**
 * To integrate with your existing SupportAssistant.tsx:
 * 
 * 1. Import the LLM client:
 *    import { queryLLM, PromptTypes } from '../lib/llm-client'
 * 
 * 2. Add an option to switch between backend API and LLM:
 *    const [useLLM, setUseLLM] = useState(false)
 * 
 * 3. Modify the handleSend function:
 */
async function handleSendExample(inputText: string, useLLM: boolean) {
  if (useLLM) {
    // Use the LLM client
    const response = await queryLLM(inputText, PromptTypes.BASE)
    return {
      response: response.answer,
      citations: response.sources,
      confidence: response.confidence
    }
  } else {
    // Use your existing backend API
    // const response = await api.sendAssistantMessage(inputText, context)
    // return response
  }
}

// ============================================================
// USAGE INSTRUCTIONS
// ============================================================
/**
 * HOW TO USE THESE EXAMPLES:
 * 
 * 1. Start the LLM server with ngrok:
 *    python llm_server_ngrok.py
 * 
 * 2. Copy the ngrok URL (e.g., https://abc123.ngrok.io)
 * 
 * 3. Either:
 *    a) Set it in .env: VITE_LLM_ENDPOINT=https://abc123.ngrok.io
 *    b) Or use the LLMSettings component to update it dynamically
 * 
 * 4. Import and use any of the examples above in your components
 * 
 * 5. The LLM will automatically use your knowledge base to answer questions
 * 
 * RECOMMENDED INTEGRATION:
 * - Use PromptTypes.SHORT for quick help tooltips
 * - Use PromptTypes.BASE for general chat
 * - Use PromptTypes.COMPLEX for detailed explanations
 * - Check health status before making requests
 */

export default {
  SimpleLLMQuery,
  LLMSupportAssistant,
  LLMHealthStatus,
  LLMSettings,
  PromptTypeExample,
}

