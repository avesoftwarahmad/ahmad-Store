# Week 5 MVP - Critical Fixes Requirements

## Introduction

This specification addresses critical bugs and missing functionality that prevent the Week 5 MVP from meeting assignment requirements. The project is 88% complete but has 4-5 critical issues that must be fixed for successful submission.

## Glossary

- **Intent Classifier**: Module that categorizes user input into predefined intents
- **Function Registry**: System for registering and executing assistant functions
- **SSE**: Server-Sent Events for real-time communication
- **Analytics Aggregation**: Database-level calculations for business metrics
- **Seed Data**: Initial database content for testing and demonstration

## Requirements

### Requirement 1: Intent Classification System

**User Story:** As a system administrator, I want the intent classification system to work correctly so that the assistant can properly categorize user queries and respond appropriately.

#### Acceptance Criteria

1. WHEN the intent classifier module is imported, THE system SHALL export INTENTS constant, classifyIntent function, and detectIntent function
2. WHEN a user query is processed, THE classifyIntent function SHALL return one of the 7 defined intents
3. WHEN tests are executed, THE intent classification tests SHALL pass without import errors
4. WHERE the intent is policy_question, THE system SHALL trigger knowledge base lookup
5. IF an unknown query is received, THEN THE system SHALL default to chitchat intent

### Requirement 2: Function Registry Completion

**User Story:** As a customer, I want to retrieve my orders by email so that I can track my purchase history through the assistant.

#### Acceptance Criteria

1. WHEN getCustomerOrders function is called with valid email, THE system SHALL return customer orders
2. WHEN the function registry processes email lookup, THE system SHALL use correct regex syntax
3. IF customer email is not found, THEN THE system SHALL return appropriate error message
4. WHILE processing customer lookup, THE system SHALL handle case-insensitive email matching
5. THE function registry SHALL execute without syntax errors

### Requirement 3: Analytics Response Format

**User Story:** As an administrator, I want analytics endpoints to return structured data so that the dashboard can display business metrics correctly.

#### Acceptance Criteria

1. WHEN daily revenue analytics are requested, THE system SHALL return aggregation metadata
2. THE analytics response SHALL include pipeline information for transparency
3. WHEN integration tests run, THE system SHALL provide expected response structure
4. WHERE date filters are applied, THE system SHALL include filter metadata in response
5. THE response format SHALL indicate database aggregation method was used

### Requirement 4: Database Seed Completion

**User Story:** As a tester, I want complete seed data including orders so that I can test all system functionality with realistic data.

#### Acceptance Criteria

1. WHEN database seeding runs, THE system SHALL create orders for the demo user
2. THE seed data SHALL include 15-20 orders with various statuses
3. WHEN demouser@example.com logs in, THE system SHALL show existing order history
4. WHERE orders are created, THE system SHALL include proper relationships to customers and products
5. THE orders SHALL have realistic timestamps and status progression

### Requirement 5: Assistant Identity Protection

**User Story:** As a customer, I want to interact with a human-like assistant so that I have a natural customer service experience without knowing it's an AI system.

#### Acceptance Criteria

1. WHEN asked about identity, THE assistant SHALL never reveal AI model names
2. THE assistant SHALL not mention "ChatGPT", "Claude", "Llama", or "AI"
3. WHEN identity tests run, THE system SHALL pass all identity protection tests
4. WHERE responses are generated, THE system SHALL sanitize forbidden terms
5. THE assistant SHALL maintain consistent human identity as "Alex"