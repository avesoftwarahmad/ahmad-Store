// assistant/intent-classifier.js

// Define keywords for each intent (ordered by priority)
const INTENT_KEYWORDS = {
  violation: ["stupid", "idiot", "hate", "abuse", "kill", "terror", "offensive"],
  complaint: ["problem", "issue", "wrong", "broken", "late", "missing", "damaged", "defective", "not working", "disappointed", "unhappy", "frustrated"],
  policy_question: ["return", "refund", "warranty", "shipping", "policy", "exchange", "delivery", "guarantee", "how long", "what if"],
  order_status: ["where", "track", "status", "order", "delivered", "progress", "my order"],
  product_search: ["find", "search", "buy", "product", "item", "show me", "catalog", "available", "stock", "looking for"],
  chitchat: ["hello", "hi", "thanks", "good morning", "how are you", "hey", "bye", "good evening", "thank you"],
  off_topic: ["movie", "weather", "sports", "random", "joke", "news", "politics"]
};

// Define intent constants for test compatibility
const INTENTS = {
  POLICY_QUESTION: 'policy_question',
  ORDER_STATUS: 'order_status',
  PRODUCT_SEARCH: 'product_search',
  COMPLAINT: 'complaint',
  CHITCHAT: 'chitchat',
  OFF_TOPIC: 'off_topic',
  VIOLATION: 'violation'
};

/**
 * Detects user intent based on keyword matching.
 * @param {string} userQuery - The user input
 * @returns {object} - Object with { intent, confidence }
 */
function detectIntent(userQuery) {
  const query = userQuery.toLowerCase();

  // Loop through all intents and check for keyword match
  for (const [intent, keywords] of Object.entries(INTENT_KEYWORDS)) {
    const matches = keywords.filter(kw => query.includes(kw));
    if (matches.length > 0) {
      // Calculate confidence based on number of matching keywords
      const confidence = Math.min((matches.length / keywords.length) + 0.5, 1.0);
      return { intent, confidence };
    }
  }

  // Fallback if no match found
  return { intent: INTENTS.CHITCHAT, confidence: 0.3 };
}

// Alias for test compatibility
const classifyIntent = detectIntent;

module.exports = {
  detectIntent,
  classifyIntent,
  INTENTS
};
