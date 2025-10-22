/**
 * Local LLM using Transformers.js
 * Small, fast model that runs locally without external dependencies
 */

let pipeline = null;
let modelLoaded = false;

// Initialize model (lazy loading)
async function initializeModel() {
  if (modelLoaded) return true;
  
  try {
    console.log('🤖 Loading local LLM model...');
    
    // Use dynamic import for transformers
    const { pipeline: createPipeline } = await import('@xenova/transformers');
    
    // Use a small, fast model (DistilGPT2 - only ~80MB)
    pipeline = await createPipeline(
      'text-generation',
      'Xenova/distilgpt2',
      { quantized: true } // Use quantized version for speed
    );
    
    modelLoaded = true;
    console.log('✅ Local LLM model loaded successfully!');
    return true;
  } catch (error) {
    console.log('⚠️ Local LLM not available:', error.message);
    modelLoaded = false;
    return false;
  }
}

/**
 * Generate text using local LLM
 */
async function generateText(prompt, maxLength = 100) {
  if (!modelLoaded) {
    const initialized = await initializeModel();
    if (!initialized) return null;
  }
  
  try {
    const result = await pipeline(prompt, {
      max_new_tokens: maxLength,
      temperature: 0.7,
      do_sample: true,
      top_k: 50,
      top_p: 0.95,
      repetition_penalty: 1.2,
      num_return_sequences: 1
    });
    
    if (result && result[0] && result[0].generated_text) {
      // Extract only the new text (remove the prompt)
      let text = result[0].generated_text;
      if (text.startsWith(prompt)) {
        text = text.substring(prompt.length).trim();
      }
      
      // Clean up the response
      text = cleanResponse(text);
      return text;
    }
    
    return null;
  } catch (error) {
    console.error('LLM generation error:', error.message);
    return null;
  }
}

/**
 * Clean and improve the generated response
 */
function cleanResponse(text) {
  // Remove incomplete sentences at the end
  const sentences = text.match(/[^.!?]+[.!?]+/g) || [];
  if (sentences.length > 0) {
    text = sentences.join(' ');
  }
  
  // Remove any markdown or special characters
  text = text.replace(/[*_#`]/g, '');
  
  // Limit to reasonable length (2-3 sentences max)
  const firstSentences = sentences.slice(0, 3).join(' ');
  
  return firstSentences.trim();
}

/**
 * Generate natural response based on context
 */
async function generateNaturalResponse(userQuery, context, intent) {
  let prompt = '';
  
  switch (intent) {
    case 'chitchat':
      prompt = `You are Alex, a friendly shopping assistant. Respond warmly and naturally to: "${userQuery}"\n\nResponse:`;
      break;
      
    case 'policy_question':
      prompt = `You are a helpful assistant. Based on this policy: "${context}", answer the question: "${userQuery}"\n\nAnswer:`;
      break;
      
    case 'complaint':
      prompt = `You are an empathetic customer support specialist. Respond to this complaint: "${userQuery}"\n\nResponse:`;
      break;
      
    default:
      return null;
  }
  
  return await generateText(prompt, 80);
}

module.exports = {
  initializeModel,
  generateText,
  generateNaturalResponse,
  isModelLoaded: () => modelLoaded
};

