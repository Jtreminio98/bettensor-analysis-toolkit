#!/bin/bash

# 🚀 Bettensor Predictions Extractor - Setup Script
# One-click setup for Ubuntu/Linux systems

set -e  # Exit on any error

echo "🚀 BETTENSOR PREDICTIONS EXTRACTOR SETUP"
echo "========================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    echo "   Install with: sudo apt install python3 python3-pip python3-venv"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Create virtual environment
echo "🐍 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies step by step to handle failures gracefully
echo "📚 Installing dependencies..."

# Core packages first
echo "  Installing core packages..."
pip install numpy torch sqlite3 || echo "⚠️  Some core packages may already be installed"

# Try full bittensor install, fallback to no-deps
echo "  Installing bittensor..."
if ! pip install bittensor==9.7.0; then
    echo "  ⚠️  Full bittensor install failed, trying without dependencies..."
    pip install bittensor==9.7.0 --no-deps
fi

# Install remaining dependencies
echo "  Installing remaining dependencies..."
pip install aiohttp pydantic setuptools wheel
pip install munch msgpack nest-asyncio netaddr scalecodec retry pycryptodome
pip install async-substrate-interface websockets xxhash || echo "⚠️  Some optional packages may not install"

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data logs config
mkdir -p data/bettensor/validator/state

# Make scripts executable
echo "🔧 Setting script permissions..."
chmod +x scripts/*.py 2>/dev/null || echo "⚠️  Some scripts may not be executable"

# Initialize database
echo "💾 Initializing database..."
python3 scripts/test_database_setup.py

# Create run script
echo "📝 Creating run script..."
cat > run.sh << 'EOF'
#!/bin/bash
echo "🚀 Starting Bettensor Prediction Extraction"
echo "Time: $(date)"

# Activate virtual environment
source venv/bin/activate

# Change to project directory
cd "$(dirname "$0")"

# Extract predictions
echo "📊 Extracting predictions..."
python3 scripts/get_predictions.py

# Analyze consensus
echo "🔍 Analyzing consensus..."
python3 scripts/analyze_consensus.py

echo "✅ Extraction complete: $(date)"
EOF

chmod +x run.sh

# Create quick analysis script
echo "📈 Creating analysis script..."
cat > analyze.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
cd "$(dirname "$0")"
python3 scripts/analyze_consensus.py
EOF

chmod +x analyze.sh

# Create status check script
echo "🔍 Creating status script..."
cat > status.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
cd "$(dirname "$0")"
python3 scripts/system_summary.py
EOF

chmod +x status.sh

echo ""
echo "✅ SETUP COMPLETE!"
echo "==================="
echo ""
echo "🎯 Quick Commands:"
echo "  ./run.sh           - Extract predictions and analyze"
echo "  ./analyze.sh       - Analyze existing predictions"  
echo "  ./status.sh        - Check system status"
echo ""
echo "📋 Manual Commands:"
echo "  source venv/bin/activate                    # Activate environment"
echo "  python3 scripts/get_predictions.py         # Extract predictions"
echo "  python3 scripts/analyze_consensus.py       # Analyze consensus"
echo "  python3 scripts/inspect_database.py        # View database"
echo ""
echo "🔧 Configuration:"
echo "  Edit scripts/get_predictions.py to configure your wallet"
echo ""
echo "🚀 Ready to extract predictions!"
echo "   Run: ./run.sh"
