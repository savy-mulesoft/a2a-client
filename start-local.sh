#!/bin/bash

echo "======================================"
echo "A2A Client - Local Startup"
echo "======================================"
echo ""

# Check if Maven is available
if ! command -v mvn &> /dev/null; then
    echo "❌ Maven not found. Please install Maven first."
    exit 1
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python3 first."
    exit 1
fi

echo "Choose startup option:"
echo "1. Flask Server only (Easiest - Recommended for testing)"
echo "2. Mule Application only (For CloudHub deployment prep)"
echo "3. Both Flask and Mule (Full stack)"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "🚀 Starting Flask Server..."
        echo "   URL: http://localhost:8082"
        echo "   Press Ctrl+C to stop"
        echo ""
        PORT=8082 python3 flask-demo-server-fixed.py
        ;;
    2)
        echo ""
        echo "🚀 Starting Mule Application..."
        echo "   URL: http://localhost:8081"
        echo "   API Endpoints: /api/onboard, /api/chat, /api/skills"
        echo "   Press Ctrl+C to stop"
        echo ""
        mvn clean package mule:run
        ;;
    3)
        echo ""
        echo "🚀 Starting both servers..."
        echo "   Flask UI: http://localhost:8082"
        echo "   Mule API: http://localhost:8081"
        echo ""
        echo "Starting Mule in background..."
        mvn clean package mule:run > /tmp/mule.log 2>&1 &
        MULE_PID=$!
        echo "Mule PID: $MULE_PID"
        echo ""
        echo "Waiting for Mule to start..."
        sleep 10
        echo ""
        echo "Starting Flask server..."
        PORT=8082 python3 flask-demo-server-fixed.py &
        FLASK_PID=$!
        echo "Flask PID: $FLASK_PID"
        echo ""
        echo "Both servers running!"
        echo "Open: http://localhost:8082"
        echo ""
        echo "Press Ctrl+C to stop both servers"
        
        # Wait for interrupt
        trap "echo ''; echo 'Stopping servers...'; kill $MULE_PID $FLASK_PID 2>/dev/null; exit" INT
        wait
        ;;
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

