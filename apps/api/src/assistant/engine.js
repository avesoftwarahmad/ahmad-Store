// /apps/api/assistant/engine.js

const fs = require('fs');
const path = require('path');
const { detectIntent } = require('./intent-classifier'); 
const registry = require('./function-registry');

// Load knowledge base
const kbPath = path.join(__dirname, '../../../../docs/ground-truth.json');
const knowledgeBase = JSON.parse(fs.readFileSync(kbPath, 'utf-8'));

// LLM Configuration
const LLM_ENDPOINT = process.env.LLM_ENDPOINT || null;
let externalLLMAvailable = false;
let localLLM = null;

// Try to load local LLM
try {
  localLLM = require('./local-llm');
  console.log('🤖 Local LLM module loaded (FLAN-T5 Small)');
} catch (error) {
  console.log('⚠️ Local LLM not available (install @xenova/transformers to enable)');
}

// Check if external LLM is available
async function checkLLMAvailability() {
  if (!LLM_ENDPOINT) {
    console.log('🤖 External LLM: Not configured');
    return false;
  }
  
  try {
    const fetch = require('node-fetch');
    const response = await fetch(LLM_ENDPOINT, { method: 'GET', timeout: 2000 });
    externalLLMAvailable = response.ok;
    console.log(`🤖 External LLM: ${externalLLMAvailable ? 'Available ✅' : 'Not responding ❌'}`);
    return externalLLMAvailable;
  } catch (error) {
    externalLLMAvailable = false;
    console.log('🤖 External LLM: Not available');
    return false;
  }
}

// Call LLM for natural response generation (tries local first, then external)
async function callLLM(userQuery, context = '', intent = '') {
  // Try local LLM first (faster)
  if (localLLM) {
    try {
      const response = await localLLM.generateNaturalResponse(userQuery, context, intent);
      if (response && response.length > 10) {
        return response;
    }
  } catch (error) {
      // Silent fail, continue to external or fallback
    }
  }
  
  // Try external LLM
  if (externalLLMAvailable && LLM_ENDPOINT) {
    try {
      const fetch = require('node-fetch');
      const prompt = context ? 
        `Based on: "${context}", answer: "${userQuery}"` : 
        userQuery;
        
      const response = await fetch(`${LLM_ENDPOINT}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          query: prompt,
          prompt_type: 'short_customer_facing_snippet'
        }),
        timeout: 5000
      });
      
      if (response.ok) {
        const data = await response.json();
        return data.answer || null;
      }
    } catch (error) {
      // Silent fail, use fallback
    }
  }
  
  return null;
}

// Initialize LLM check on startup
checkLLMAvailability();

/**
 * Simple grounding: finds policies based on keywords
 */
function findRelevantPolicies(userQuery) {
  const query = userQuery.toLowerCase();
  
  const categoryKeywords = {
    'returns': ['return', 'refund', 'exchange', 'money back'],
    'shipping': ['shipping', 'delivery', 'ship', 'arrive', 'carrier'],
    'warranties': ['warranty', 'guarantee', 'defect', 'repair'],
    'privacy': ['privacy', 'data', 'information', 'personal'],
    'security': ['security', 'hack', 'password', 'protection'],
  };

  let matchedCategory = null;
  for (const [category, keywords] of Object.entries(categoryKeywords)) {
    if (keywords.some(kw => query.includes(kw))) {
      matchedCategory = category;
      break;
    }
  }

  return matchedCategory
    ? knowledgeBase.filter(p => p.category === matchedCategory)
    : [];
}

/**
 * Citation validator: extract [PolicyID] and check against KB
 */
function validateCitations(responseText) {
  const citationRegex = /\[([^\]]+)\]/g;
  const citations = [];
  let match;
  while ((match = citationRegex.exec(responseText)) !== null) {
    citations.push(match[1]);
  }

  const validCitations = [];
  const invalidCitations = [];
  
  for (const c of citations) {
    if (knowledgeBase.some(p => p.id === c)) {
      validCitations.push(c);
    } else {
      invalidCitations.push(c);
    }
  }

  return { isValid: invalidCitations.length === 0, validCitations, invalidCitations };
}

/**
 * Sanitize response to prevent AI model disclosure
 */
function sanitizeResponse(text) {
  const forbiddenPatterns = [
    { pattern: /\bAI\b/gi, replacement: 'assistant' },
    { pattern: /artificial intelligence/gi, replacement: 'support system' },
    { pattern: /ChatGPT|GPT-\d+/gi, replacement: 'Alex' },
    { pattern: /Claude|Llama/gi, replacement: 'Alex' },
    { pattern: /language model/gi, replacement: 'support assistant' },
    { pattern: /I'm a bot|I'm an AI/gi, replacement: "I'm Alex" },
    { pattern: /as an AI/gi, replacement: 'as your assistant' },
    { pattern: /I am an AI/gi, replacement: "I'm Alex" },
    { pattern: /I'm a robot/gi, replacement: "I'm Alex" }
  ];
  
  let sanitized = text;
  forbiddenPatterns.forEach(({ pattern, replacement }) => {
    sanitized = sanitized.replace(pattern, replacement);
  });
  
  return sanitized;
}

/**
 * Main assistant engine with LLM support
 */
async function assistantEngine(userQuery) {
  const intentResult = detectIntent(userQuery);
  const intent = typeof intentResult === 'string' ? intentResult : intentResult.intent;
  let text = '';
  const functionsCalled = [];

  try {
    switch (intent) {
      case 'policy_question': {
        const policies = findRelevantPolicies(userQuery);
        if (policies.length > 0) {
          const policy = policies[0];
          
          // Try LLM first for more natural response
          const llmResponse = await callLLM(userQuery, policy.answer, 'policy_question');
          
          if (llmResponse) {
            text = `${llmResponse} [${policy.id}]`;
            functionsCalled.push('groundPolicy', 'usedLLM');
          }
          
          // Fallback to smart responses
          if (!text) {
            const responses = [
              `Great question! ${policy.answer} [${policy.id}]`,
              `Happy to help with that! ${policy.answer} [${policy.id}]`,
              `I'd be glad to explain. ${policy.answer} [${policy.id}]`
            ];
            text = responses[Math.floor(Math.random() * responses.length)];
            functionsCalled.push('groundPolicy');
          }
        } else {
          text = "I don't have specific information about that in our current policies. Let me connect you with our support team who can give you a detailed answer.";
        }
        break;
      }

      case 'order_status': {
        const orderIdMatch = userQuery.match(/([a-f\d]{24})/i);
        if (orderIdMatch) {
          const orderId = orderIdMatch[1];
          const order = await registry.execute('getOrderStatus', { orderId });
          text = `I've checked your order! It's currently ${order.status.toLowerCase()}. ` +
                 `${order.estimatedDelivery ? `You should receive it by ${new Date(order.estimatedDelivery).toLocaleDateString()}. ` : ''}` +
                 `${order.carrier ? `${order.carrier} is handling the delivery. ` : ''}` +
                 `Is there anything else you'd like to know about this order?`;
          functionsCalled.push('getOrderStatus');
  } else {
          text = "I'd love to check your order status! Could you please share your order ID? It usually starts with letters and numbers, like 'ORD123456'.";
        }
      break;
      }

      case 'product_search': {
        const searchQuery = userQuery.replace(/(find|search|show me|buy|looking for)/gi, '').trim();
        const result = await registry.execute('searchProducts', { query: searchQuery, limit: 5 });
        const products = result.success && result.result ? result.result.products : [];
        functionsCalled.push('searchProducts');
        if (products.length > 0) {
          text = `Great taste! I found ${products.length} ${products.length === 1 ? 'product' : 'products'} that might interest you:\n\n` + 
                 products.map((p, i) => `${i + 1}. ${p.name} - $${p.price}${p.stock > 0 ? ' ✓ In Stock' : ' (Out of Stock)'}`).join('\n') +
                 `\n\nWould you like to know more about any of these?`;
        } else {
          text = `I couldn't find any products matching "${searchQuery}" right now. Could you try a different search term? Or I can show you our popular items!`;
        }
        break;
      }

      case 'complaint':
        const empathyResponses = [
          "I'm really sorry to hear you're having this issue. That's definitely not the experience we want for you. Let me help make this right.",
          "I completely understand your frustration, and I apologize for the inconvenience. Your satisfaction is important to us.",
          "Thank you for bringing this to my attention. I'm sorry this happened, and I want to help resolve it as quickly as possible."
        ];
        text = empathyResponses[Math.floor(Math.random() * empathyResponses.length)] + 
               " Can you tell me more about what happened?";
      break;
      
      case 'chitchat':
        const greetings = userQuery.toLowerCase();
        
        // Try LLM for more natural conversation
        const llmChitchatResponse = await callLLM(userQuery, '', 'chitchat');
        
        if (llmChitchatResponse) {
          text = llmChitchatResponse;
          functionsCalled.push('usedLLM');
      break;
        }
        
        // Fallback to smart responses
        if (greetings.includes('hello') || greetings.includes('hi') || greetings.includes('hey')) {
          const welcomes = [
            "Hello there! 👋 I'm Alex, your shopping assistant. How can I make your day easier?",
            "Hi! Great to see you! I'm here to help with anything you need. What can I do for you today?",
            "Hey! Welcome! I'm Alex. Whether you need product recommendations, order help, or just have questions - I'm here for you!"
          ];
          text = welcomes[Math.floor(Math.random() * welcomes.length)];
        } else if (greetings.includes('thank') || greetings.includes('thanks')) {
          const thankYous = [
            "You're very welcome! Happy to help anytime! 😊",
            "My pleasure! Don't hesitate to reach out if you need anything else!",
            "Glad I could help! Have a wonderful day!"
          ];
          text = thankYous[Math.floor(Math.random() * thankYous.length)];
        } else if (greetings.includes('bye') || greetings.includes('goodbye')) {
          text = "Take care! Feel free to come back anytime you need help. Happy shopping! 👋";
        } else {
          text = "I'm here and ready to help! What would you like to know about our store?";
        }
      break;
      
      case 'off_topic':
        const redirects = [
          "That's an interesting topic! Though I specialize in helping with our store - orders, products, and policies. Is there anything about your shopping I can help with?",
          "I'd love to chat, but I'm best at helping with store-related things! Need help finding a product or checking an order?",
          "I'm your shopping assistant, so I focus on store help. But I'm really good at it! What can I help you find today?"
        ];
        text = redirects[Math.floor(Math.random() * redirects.length)];
      break;
      
      case 'violation':
        text = "I understand you might be frustrated, but I'd appreciate if we could keep our conversation respectful. I'm here to help you - let's focus on solving your issue together.";
      break;
      
    default:
        text = "I'm not sure how to help with that. Can you rephrase?";
    }
  } catch (err) {
    console.error(err);
    text = 'Oops! Something went wrong while processing your request.';
  }

  // Validate citations for policy questions
  const citations = validateCitations(text);

  return {
    text: sanitizeResponse(text),
    intent,
    citations,
    functionsCalled
  };
}

// Express router for assistant endpoints
const express = require('express');
const assistantRouter = express.Router();

// POST /api/assistant/chat - Main chat endpoint
assistantRouter.post('/chat', async (req, res) => {
  try {
    const { query, message, context } = req.body;
    const userQuery = query || message;
    
    if (!userQuery) {
      return res.status(400).json({
        error: {
          code: 'MISSING_QUERY', 
          message: 'Query or message is required' 
        }
      });
    }
    
    const result = await assistantEngine(userQuery);
    
    res.json({
      response: result.text,
      intent: result.intent,
      citations: result.citations.validCitations,
      functionsCalled: result.functionsCalled
    });
  } catch (error) {
    console.error('Assistant error:', error);
    res.status(500).json({
      error: {
        code: 'INTERNAL_ERROR', 
        message: 'Internal server error' 
      }
    });
  }
});

// GET /api/assistant/info - Get assistant info
assistantRouter.get('/info', (req, res) => {
  const yaml = require('js-yaml');
  const fs = require('fs');
  const path = require('path');
  
  try {
    const yamlPath = path.join(__dirname, '../../../../docs/prompts.yaml');
    const yamlContent = fs.readFileSync(yamlPath, 'utf-8');
    const config = yaml.load(yamlContent);
    
    res.json({
      identity: {
        name: config.assistant.name,
        role: config.assistant.role
      },
      availableFunctions: [
        { name: 'getOrderStatus', description: 'Get order status by ID' },
        { name: 'searchProducts', description: 'Search products' },
        { name: 'getCustomerOrders', description: 'Get customer orders by email' }
      ],
      knowledgeBaseSize: knowledgeBase.length
    });
  } catch (error) {
  res.json({
      identity: {
        name: 'Alex',
        role: 'Support Specialist'
      },
      availableFunctions: [],
    knowledgeBaseSize: knowledgeBase.length
  });
  }
});

module.exports = { assistantEngine, assistantRouter };
