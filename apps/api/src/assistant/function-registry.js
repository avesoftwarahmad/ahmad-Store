const { getDB } = require('../db');
const { ObjectId } = require('mongodb');

class FunctionRegistry {
  constructor() {
    this.functions = {};
  }

  register(name, fn, schema = {}) {
    this.functions[name] = { fn, schema };
  }

  getAllSchemas() {
    const schemas = [];
    for (const [name, { schema }] of Object.entries(this.functions)) {
      schemas.push({ name, ...schema });
    }
    return schemas;
  }
  
  async execute(name, args) {
    if (!this.functions[name]) {
      throw new Error(`Function "${name}" is not registered`);
    }
    return await this.functions[name].fn(args);
  }
}

const registry = new FunctionRegistry();

// 1. Get order status by orderId
registry.register('getOrderStatus', async ({ orderId }) => {
  try {
    const db = getDB();
    const order = await db.collection('orders').findOne({ _id: new ObjectId(orderId) });
    if (!order) throw new Error('Order not found');
    return order;
    } catch (error) {
    throw new Error(`Failed to get order: ${error.message}`);
  }
}, { orderId: 'string' });

// 2. Search products
registry.register('searchProducts', async ({ query, limit = 10 }) => {
  try {
        const db = getDB();
    const products = await db.collection('products')
      .find({
        name: { $regex: query, $options: 'i' }
      })
      .limit(limit)
      .toArray();
    return { success: true, result: { products, count: products.length } };
  } catch (error) {
    throw new Error(`Failed to search products: ${error.message}`);
  }
}, { query: 'string', limit: 'number' });

// 3. Get customer orders by email
registry.register('getCustomerOrders', async ({ email }) => {
  try {
        const db = getDB();
        
    // Escape special regex characters in email
    const escapedEmail = email.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    
    // Find customer by email (case-insensitive)
    const customer = await db.collection('customers').findOne({ 
      email: new RegExp(`^${escapedEmail}$`, 'i') 
    });
        
        if (!customer) {
      return { success: false, error: 'Customer not found' };
        }
        
    // Get customer orders
        const orders = await db.collection('orders')
          .find({ customerId: customer._id.toString() })
          .toArray();
    
    return { success: true, result: orders };
  } catch (error) {
    return { success: false, error: `Failed to get customer orders: ${error.message}` };
  }
}, { email: 'string' });

module.exports = registry;
