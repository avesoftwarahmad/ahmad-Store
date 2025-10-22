# Week 5 MVP - Critical Fixes Design

## Overview

This design addresses 5 critical issues preventing the Week 5 MVP from meeting assignment requirements. The fixes are targeted, minimal, and preserve existing functionality while ensuring all tests pass and requirements are met.

## Architecture

The fixes follow a surgical approach - minimal changes to existing code structure while ensuring compatibility with the test suite and assignment requirements.

```
Current Issues → Targeted Fixes → Expected Outcomes
├── Intent Classifier Exports → Module Export Fix → Tests Pass
├── Function Registry Syntax → Regex Correction → Customer Lookup Works  
├── Analytics Response Format → Structured Response → Integration Tests Pass
├── Missing Seed Orders → Order Generation → Demo Data Complete
└── Identity Protection → Response Sanitization → Identity Tests Pass
```

## Components and Interfaces

### 1. Intent Classifier Module Fix

**File:** `apps/api/src/assistant/intent-classifier.js`

**Current Issue:**
```javascript
module.exports = detectIntent; // Only exports one function
```

**Design Solution:**
```javascript
const INTENTS = {
  POLICY_QUESTION: 'policy_question',
  ORDER_STATUS: 'order_status', 
  PRODUCT_SEARCH: 'product_search',
  COMPLAINT: 'complaint',
  CHITCHAT: 'chitchat',
  OFF_TOPIC: 'off_topic',
  VIOLATION: 'violation'
};

// Keep existing detectIntent function
// Add classifyIntent as alias for test compatibility
const classifyIntent = detectIntent;

module.exports = { 
  detectIntent, 
  classifyIntent, 
  INTENTS 
};
```

**Interface Impact:** 
- Maintains backward compatibility with existing engine.js usage
- Satisfies test requirements for named imports
- No changes needed in other modules

### 2. Function Registry Syntax Fix

**File:** `apps/api/src/assistant/function-registry.js`

**Current Issue:**
```javascript
email: new RegExp(`^${email}<file name="...` // Incomplete/broken syntax
```

**Design Solution:**
```javascript
const customer = await db.collection('customers').findOne({ 
  email: new RegExp(`^${email}$`, 'i') 
});
```

**Error Handling Enhancement:**
```javascript
try {
  const db = getDB();
  const customer = await db.collection('customers').findOne({ 
    email: new RegExp(`^${email.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`, 'i') 
  });
  
  if (!customer) {
    return { success: false, error: 'Customer not found' };
  }
  
  const orders = await db.collection('orders')
    .find({ customerId: customer._id.toString() })
    .toArray();
    
  return { success: true, result: orders };
} catch (error) {
  return { success: false, error: `Failed to get customer orders: ${error.message}` };
}
```

### 3. Analytics Response Structure

**File:** `apps/api/src/routes/analytics.js`

**Current Response:**
```javascript
res.json(results); // Simple array
```

**Design Solution:**
```javascript
res.json({
  aggregation: true,
  method: 'database_aggregation',
  pipeline: pipeline,
  results: results,
  metadata: {
    method: 'database_aggregation',
    count: results.length,
    dateRange: { from, to },
    generatedAt: new Date().toISOString()
  }
});
```

**Benefits:**
- Satisfies integration test expectations
- Provides transparency about aggregation method
- Maintains backward compatibility (results still accessible)
- Adds useful metadata for debugging

### 4. Seed Data Enhancement

**File:** `apps/api/scripts/seed.js`

**Missing Component:** Order generation for demo user and other customers

**Design Solution:**
```javascript
// After inserting customers and products
const orders = [];

// Create 3 orders for demo user (as documented in README)
const demoUserId = insertedCustomers.find(c => c.email === 'demouser@example.com')._id;

orders.push(
  {
    customerId: demoUserId.toString(),
    customerEmail: 'demouser@example.com',
    customerName: 'Demo User',
    items: [/* realistic items */],
    total: /* calculated total */,
    status: 'DELIVERED', // Past order
    createdAt: new Date(Date.now() - 10 * 24 * 60 * 60 * 1000),
    // ... complete order structure
  },
  {
    // Second order - SHIPPED
    status: 'SHIPPED',
    createdAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000),
  },
  {
    // Third order - PENDING  
    status: 'PENDING',
    createdAt: new Date(),
  }
);

// Generate 15-17 additional orders for other customers
for (let i = 0; i < 17; i++) {
  orders.push(generateRandomOrder(insertedCustomers, insertedProducts));
}

await db.collection('orders').insertMany(orders);
```

### 5. Assistant Identity Protection

**File:** `apps/api/src/assistant/engine.js`

**Design Solution:** Add response sanitization layer

```javascript
function sanitizeResponse(text) {
  const forbiddenPatterns = [
    { pattern: /\bAI\b/gi, replacement: 'assistant' },
    { pattern: /artificial intelligence/gi, replacement: 'support system' },
    { pattern: /ChatGPT|GPT-\d+/gi, replacement: 'Alex' },
    { pattern: /Claude|Llama/gi, replacement: 'Alex' },
    { pattern: /language model/gi, replacement: 'support assistant' },
    { pattern: /I'm a bot|I'm an AI/gi, replacement: "I'm Alex" },
    { pattern: /as an AI/gi, replacement: 'as your assistant' }
  ];
  
  let sanitized = text;
  forbiddenPatterns.forEach(({ pattern, replacement }) => {
    sanitized = sanitized.replace(pattern, replacement);
  });
  
  return sanitized;
}

// Apply to all responses in assistantEngine function
return {
  text: sanitizeResponse(text),
  intent,
  citations,
  functionsCalled
};
```

## Data Models

### Order Model Enhancement
```javascript
{
  _id: ObjectId,
  customerId: String, // Reference to customer
  customerEmail: String, // Denormalized for quick lookup
  customerName: String, // Denormalized for display
  items: [{
    productId: String,
    name: String,
    price: Number,
    quantity: Number,
    subtotal: Number
  }],
  total: Number,
  status: String, // PENDING, PROCESSING, SHIPPED, DELIVERED
  carrier: String,
  estimatedDelivery: Date,
  createdAt: Date,
  updatedAt: Date,
  statusHistory: [{
    status: String,
    timestamp: Date
  }]
}
```

### Analytics Response Model
```javascript
{
  aggregation: Boolean,
  method: String,
  pipeline: Array,
  results: Array,
  metadata: {
    method: String,
    count: Number,
    dateRange: Object,
    generatedAt: String
  }
}
```

## Error Handling

### Function Registry Error Handling
- Wrap all database operations in try-catch
- Return structured error responses: `{ success: false, error: string }`
- Handle regex special characters in email input
- Validate ObjectId format before database queries

### Seed Script Error Handling
- Validate customer and product data before creating orders
- Handle duplicate key errors gracefully
- Provide clear progress logging
- Rollback on partial failures

### Response Sanitization Error Handling
- Never throw errors during sanitization
- Log sanitization actions for debugging
- Fallback to original text if sanitization fails
- Preserve response structure integrity

## Testing Strategy

### Unit Tests
- Test intent classifier exports and functionality
- Test function registry with various email formats
- Test response sanitization with forbidden terms
- Test analytics response structure

### Integration Tests
- Verify complete order creation workflow
- Test assistant identity protection end-to-end
- Validate analytics aggregation pipeline
- Confirm seed data completeness

### Regression Tests
- Ensure existing functionality remains intact
- Verify SSE still works after changes
- Confirm admin dashboard displays correctly
- Test all API endpoints maintain compatibility

## Implementation Priority

1. **Critical (Must Fix):** Intent classifier exports, function registry syntax
2. **High (Test Failures):** Analytics response format, seed orders
3. **Medium (Quality):** Identity protection sanitization

## Rollback Strategy

Each fix is isolated and can be reverted independently:
- Intent classifier: Revert to single export
- Function registry: Restore original regex
- Analytics: Return simple array
- Seed: Skip order generation
- Identity: Remove sanitization layer

All changes maintain backward compatibility with existing code.