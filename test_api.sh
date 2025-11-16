#!/bin/bash

# API Testing Script for Enkash Chatbot

BASE_URL="http://localhost:8000"

echo "==================================="
echo "Enkash Chatbot API Testing Script"
echo "==================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo -e "${YELLOW}Test 1: Health Check${NC}"
curl -s "${BASE_URL}/health" | python -m json.tool
echo ""
echo ""

# Test 2: Upload Document
echo -e "${YELLOW}Test 2: Upload Sample Document${NC}"
if [ -f "sample_docs/enkash_api_docs.txt" ]; then
    UPLOAD_RESPONSE=$(curl -s -X POST "${BASE_URL}/api/v1/documents/upload" \
        -F "file=@sample_docs/enkash_api_docs.txt")
    echo "$UPLOAD_RESPONSE" | python -m json.tool

    # Extract document_id for later use
    DOCUMENT_ID=$(echo "$UPLOAD_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['document_id'])" 2>/dev/null)
    echo ""
    echo -e "${GREEN}Document ID: $DOCUMENT_ID${NC}"
else
    echo -e "${RED}Sample document not found!${NC}"
fi
echo ""
echo ""

# Test 3: List Documents
echo -e "${YELLOW}Test 3: List All Documents${NC}"
curl -s "${BASE_URL}/api/v1/documents" | python -m json.tool
echo ""
echo ""

# Test 4: Chat - First Message
echo -e "${YELLOW}Test 4: Send Chat Message (New Session)${NC}"
SESSION_ID="test-session-$(date +%s)"
echo "Session ID: $SESSION_ID"
curl -s -X POST "${BASE_URL}/api/v1/chat" \
    -H "Content-Type: application/json" \
    -d "{
        \"session_id\": \"$SESSION_ID\",
        \"message\": \"What is the base URL for Enkash API?\"
    }" | python -m json.tool
echo ""
echo ""

# Test 5: Chat - Follow-up Message (with context)
echo -e "${YELLOW}Test 5: Send Follow-up Message (Same Session)${NC}"
curl -s -X POST "${BASE_URL}/api/v1/chat" \
    -H "Content-Type: application/json" \
    -d "{
        \"session_id\": \"$SESSION_ID\",
        \"message\": \"How do I authenticate?\"
    }" | python -m json.tool
echo ""
echo ""

# Test 6: Get Chat History
echo -e "${YELLOW}Test 6: Get Chat History${NC}"
curl -s "${BASE_URL}/api/v1/chat/history/$SESSION_ID" | python -m json.tool
echo ""
echo ""

# Test 7: Clear Chat History
echo -e "${YELLOW}Test 7: Clear Chat History${NC}"
curl -s -X DELETE "${BASE_URL}/api/v1/chat/history/$SESSION_ID" | python -m json.tool
echo ""
echo ""

# Test 8: Delete Document (optional - uncomment to test)
# echo -e "${YELLOW}Test 8: Delete Document${NC}"
# if [ ! -z "$DOCUMENT_ID" ]; then
#     curl -s -X DELETE "${BASE_URL}/api/v1/documents/$DOCUMENT_ID" | python -m json.tool
# else
#     echo -e "${RED}No document ID available${NC}"
# fi
# echo ""
# echo ""

echo -e "${GREEN}==================================="
echo "All Tests Completed!"
echo "===================================${NC}"
