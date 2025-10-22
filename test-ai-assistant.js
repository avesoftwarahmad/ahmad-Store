/**
 * Comprehensive AI Assistant Test Suite
 */

const fetch = require('node-fetch');

const API_BASE = 'http://localhost:3001';
const colors = {
  green: '\x1b[32m',
  red: '\x1b[31m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  reset: '\x1b[0m'
};

let passedTests = 0;
let failedTests = 0;

async function testAssistant(query, expectedIntent, description) {
  try {
    const response = await fetch(`${API_BASE}/api/assistant/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    });
    
    const data = await response.json();
    
    if (data.intent === expectedIntent && data.response) {
      console.log(`${colors.green}✓${colors.reset} ${description}`);
      console.log(`  Query: "${query}"`);
      console.log(`  Intent: ${data.intent}`);
      console.log(`  Response: ${data.response.substring(0, 100)}...`);
      if (data.functionsCalled && data.functionsCalled.length > 0) {
        console.log(`  Functions: ${data.functionsCalled.join(', ')}`);
      }
      passedTests++;
      return true;
    } else {
      console.log(`${colors.red}✗${colors.reset} ${description}`);
      console.log(`  Expected: ${expectedIntent}, Got: ${data.intent}`);
      failedTests++;
      return false;
    }
  } catch (error) {
    console.log(`${colors.red}✗${colors.reset} ${description}`);
    console.log(`  Error: ${error.message}`);
    failedTests++;
    return false;
  }
}

async function testOrderStatus() {
  console.log(`\n${colors.blue}=== Testing Order Status ===${colors.reset}`);
  
  try {
    // Get real customer first
    const customersRes = await fetch(`${API_BASE}/api/customers?email=demouser@example.com`);
    const customer = await customersRes.json();
    
    if (!customer || !customer._id) {
      console.log(`${colors.yellow}⚠${colors.reset} No test customer found, skipping order tests`);
      return;
    }
    
    // Get customer's orders
    const ordersRes = await fetch(`${API_BASE}/api/orders?customerId=${customer._id}`);
    const orders = await ordersRes.json();
    
    if (orders && orders.length > 0) {
      const orderId = orders[0]._id;
      console.log(`${colors.blue}Testing with real order ID: ${orderId}${colors.reset}`);
      
      await testAssistant(
        `Check order ${orderId}`,
        'order_status',
        'Order status check with real ID'
      );
    } else {
      console.log(`${colors.yellow}⚠${colors.reset} No orders found for test customer`);
    }
  } catch (error) {
    console.log(`${colors.red}Error in order status test: ${error.message}${colors.reset}`);
  }
}

async function runAllTests() {
  console.log(`${colors.blue}╔═══════════════════════════════════════╗${colors.reset}`);
  console.log(`${colors.blue}║   AI Assistant Test Suite            ║${colors.reset}`);
  console.log(`${colors.blue}╚═══════════════════════════════════════╝${colors.reset}`);
  
  // Test 1: Policy Questions
  console.log(`\n${colors.blue}=== Testing Policy Questions ===${colors.reset}`);
  await testAssistant(
    "What is your return policy?",
    "policy_question",
    "Return policy question"
  );
  
  await testAssistant(
    "How long does shipping take?",
    "policy_question",
    "Shipping policy question"
  );
  
  await testAssistant(
    "Do you have a warranty?",
    "policy_question",
    "Warranty policy question"
  );
  
  // Test 2: Product Search
  console.log(`\n${colors.blue}=== Testing Product Search ===${colors.reset}`);
  await testAssistant(
    "Find headphones",
    "product_search",
    "Product search for headphones"
  );
  
  await testAssistant(
    "Show me laptops",
    "product_search",
    "Product search for laptops"
  );
  
  // Test 3: Chitchat
  console.log(`\n${colors.blue}=== Testing Chitchat ===${colors.reset}`);
  await testAssistant(
    "Hello",
    "chitchat",
    "Greeting"
  );
  
  await testAssistant(
    "Thanks",
    "chitchat",
    "Thank you"
  );
  
  await testAssistant(
    "Goodbye",
    "chitchat",
    "Farewell"
  );
  
  // Test 4: Complaint
  console.log(`\n${colors.blue}=== Testing Complaints ===${colors.reset}`);
  await testAssistant(
    "My order arrived broken",
    "complaint",
    "Complaint about broken item"
  );
  
  // Test 5: Off Topic
  console.log(`\n${colors.blue}=== Testing Off Topic ===${colors.reset}`);
  await testAssistant(
    "What's the weather today?",
    "off_topic",
    "Weather question (off topic)"
  );
  
  // Test 6: Order Status
  await testOrderStatus();
  
  // Summary
  console.log(`\n${colors.blue}╔═══════════════════════════════════════╗${colors.reset}`);
  console.log(`${colors.blue}║   Test Results                        ║${colors.reset}`);
  console.log(`${colors.blue}╚═══════════════════════════════════════╝${colors.reset}`);
  console.log(`${colors.green}Passed: ${passedTests}${colors.reset}`);
  console.log(`${colors.red}Failed: ${failedTests}${colors.reset}`);
  console.log(`Total: ${passedTests + failedTests}`);
  
  if (failedTests === 0) {
    console.log(`\n${colors.green}🎉 All tests passed!${colors.reset}`);
  } else {
    console.log(`\n${colors.yellow}⚠ Some tests failed${colors.reset}`);
  }
}

// Run tests
runAllTests().catch(console.error);

