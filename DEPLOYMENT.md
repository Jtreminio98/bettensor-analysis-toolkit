# 🚀 Deployment Guide - Bettensor Predictions Extractor

## 📋 **Option 1: Upload to New GitHub Repository (RECOMMENDED)**

### Step 1: Create New GitHub Repository
1. Go to https://github.com/new
2. Repository name: `bettensor-predictions`
3. Description: `Extract and analyze sports betting predictions from Bettensor network`
4. Set to **Public** (or Private if preferred)
5. ✅ Initialize with README (will be overwritten)
6. Click **Create repository**

### Step 2: Upload Your Code
```bash
# Navigate to your repository folder
cd bettensor-predictions

# Initialize git
git init

# Add all files
git add .

# Commit
git commit -m "Initial release - Bettensor Predictions Extractor v1.0"

# Add remote (replace YOUR-USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR-USERNAME/bettensor-predictions.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 📋 **Option 2: Upload as ZIP to Existing Repository**

### Add to Original Repository
```bash
# If you want to add this to your existing bettensor repository:
# Create a new branch
git checkout -b predictions-extractor

# Copy the bettensor-predictions folder contents
# Then commit and push
git add .
git commit -m "Add predictions extractor system"
git push origin predictions-extractor
```

## 🎯 **Tomorrow's Deployment on Ubuntu**

### One-Command Setup
```bash
# Clone and setup everything
git clone https://github.com/YOUR-USERNAME/bettensor-predictions.git
cd bettensor-predictions
chmod +x setup.sh
./setup.sh
```

### Manual Setup (if needed)
```bash
# 1. System setup
sudo apt update && sudo apt install python3 python3-pip python3-venv git -y

# 2. Clone repository
git clone https://github.com/YOUR-USERNAME/bettensor-predictions.git
cd bettensor-predictions

# 3. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 5. Initialize database
python3 scripts/test_database_setup.py

# 6. Configure wallet (if needed)
cp config/wallet_config.py.template config/wallet_config.py
# Edit config/wallet_config.py with your wallet details

# 7. Run extraction
./run.sh
```

## 🎮 **Daily Usage Commands**

```bash
# Quick extraction and analysis
./run.sh

# Just analyze existing data
./analyze.sh

# Check system status
./status.sh

# Manual commands
source venv/bin/activate
python3 scripts/get_predictions.py      # Extract predictions
python3 scripts/analyze_consensus.py    # Analyze consensus
python3 scripts/inspect_database.py     # View database
```

## 🔧 **Configuration**

### Wallet Configuration
Edit `config/wallet_config.py`:
```python
WALLET_CONFIG = {
    'coldkey_name': 'default',
    'hotkey_name': 'default',
    'coldkey_address': '5CLxq9EfmaJFxVzbskHmye1ybv7bn7gQi7WJDBWJdL7Jmnjs',
    'hotkey_address': '5CUpnAdsPwn2AP1G7oV4szeGwqcH8JydPFSQFAbvFJ5BhRE6',
}
```

### Automated Extraction
```bash
# Run every hour
echo "0 * * * * cd /path/to/bettensor-predictions && ./run.sh >> logs/extraction.log 2>&1" | crontab -
```

## 📊 **Expected Results**

After running `./run.sh`, you should see:
```
🚨 STRONG CONSENSUS SIGNALS (60%+ agreement)
======================================================================
🎯 Lakers vs Celtics (BASKETBALL/NBA)
   Prediction: team_a at 1.85 odds
   Strength: 🟢 STRONG (75.0%)
   Total wagered: $1,200.00
```

## 🗂️ **Repository Structure**
```
bettensor-predictions/
├── scripts/                    # Core scripts
│   ├── test_database_setup.py  # Database initialization
│   ├── get_predictions.py      # Prediction extraction
│   ├── analyze_consensus.py    # Consensus analysis
│   └── inspect_database.py     # Database inspection
├── config/                     # Configuration files
│   └── wallet_config.py.template
├── data/                       # Database storage (auto-created)
├── logs/                       # Log files (auto-created)
├── requirements.txt            # Dependencies
├── setup.sh                    # One-click setup
├── run.sh                      # Quick extraction
└── README.md                   # Documentation
```

## ✅ **Verification Checklist**

After deployment, verify:
- [ ] Database created: `data/bettensor/validator/state/validator.db`
- [ ] Virtual environment works: `source venv/bin/activate`
- [ ] Scripts executable: `./run.sh`
- [ ] Predictions extracted: `python3 scripts/analyze_consensus.py`
- [ ] Configuration loaded: Check wallet details in output

## 🆘 **Troubleshooting**

### Common Issues:
- **Permission denied**: Run `chmod +x setup.sh run.sh`
- **Module not found**: Run `source venv/bin/activate`
- **Database error**: Run `python3 scripts/test_database_setup.py`
- **No predictions**: Check wallet configuration and network connectivity

## 🎯 **Next Steps**

1. **Deploy to GitHub** using Option 1 above
2. **Test on Ubuntu** tomorrow using the one-command setup
3. **Configure automation** for regular extraction
4. **Monitor consensus signals** for betting opportunities

---

**🚀 Ready for deployment! Your system is production-ready.**
