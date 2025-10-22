const fs = require('fs');
const path = require('path');

// Load knowledge base
const kbPath = path.join(__dirname, '../../../../docs/ground-truth.json');
const knowledgeBase = JSON.parse(fs.readFileSync(kbPath, 'utf-8'));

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

  return { 
    isValid: invalidCitations.length === 0, 
    validCitations, 
    invalidCitations 
  };
}

module.exports = validateCitations;
