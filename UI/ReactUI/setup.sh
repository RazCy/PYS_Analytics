#!/bin/bash

# AI Analytics Dashboard - React.js Setup Script

echo "🚀 Setting up AI Analytics Dashboard - React.js"
echo "=============================================="

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo "❌ Node.js version 16+ is required. Current version: $(node -v)"
    exit 1
fi

echo "✅ Node.js $(node -v) detected"

# Install dependencies
echo "📦 Installing dependencies..."
npm install

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully"

# Create environment file
echo "⚙️  Creating environment configuration..."
cat > .env.local << EOF
# API Configuration
REACT_APP_API_URL=http://127.0.0.1:5000/api

# Application Configuration
REACT_APP_VERSION=1.0.0
REACT_APP_NAME=AI Analytics Dashboard

# Feature Flags
REACT_APP_ENABLE_ANALYTICS=true
REACT_APP_ENABLE_DEBUG=false

# Development
REACT_APP_DEBUG_MODE=false
REACT_APP_MOCK_API=false
EOF

echo "✅ Environment configuration created"

# Run type checking
echo "🔍 Running type checking..."
npm run type-check

if [ $? -ne 0 ]; then
    echo "⚠️  Type checking found issues. Please review and fix them."
fi

# Run linting
echo "🧹 Running linting..."
npm run lint

if [ $? -ne 0 ]; then
    echo "⚠️  Linting found issues. Run 'npm run lint:fix' to fix them automatically."
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. Start the development server: npm start"
echo "2. Open http://localhost:3000 in your browser"
echo "3. Make sure your Python API backend is running on http://127.0.0.1:5000"
echo ""
echo "Available commands:"
echo "- npm start          # Start development server"
echo "- npm build          # Build for production"
echo "- npm test           # Run tests"
echo "- npm run lint:fix   # Fix linting issues"
echo ""
echo "Happy coding! 🚀"
