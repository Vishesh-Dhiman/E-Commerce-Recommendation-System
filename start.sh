#!/bin/bash
# EMobiles - Complete Startup Guide (Linux/Mac)

echo "🚀 EMobiles E-Commerce Startup"
echo "================================"

# Step 1: Verify data and dependencies
echo -e "\n1️⃣  Verifying setup..."
python3 verify.py

if [ $? -ne 0 ]; then
    echo "❌ Verification failed"
    exit 1
fi

# Step 2: Run the all-in-one startup script
echo -e "\n2️⃣  Starting EMobiles via start.py..."
python3 start.py

# The app will be available at http://localhost:5000
