#!/bin/bash
# Start ngrok tunnel for the Adventure Game web server
# This creates a public URL that anyone can use to play the game

echo "🎮 Starting Adventure Game Public Tunnel..."
echo ""
echo "Your game will be accessible at the URL shown below."
echo "Share this link with anyone to let them play!"
echo ""

ngrok http 5000 --log=stdout
