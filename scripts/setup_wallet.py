#!/usr/bin/env python3
"""
Wallet Setup and Verification Script
Helps setup and verify Bittensor wallet configuration
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_bittensor_installation():
    """Check if Bittensor is properly installed"""
    print("🔍 Checking Bittensor installation...")
    
    try:
        import bittensor as bt
        print(f"✅ Bittensor version: {bt.__version__}")
        return True
    except ImportError:
        print("❌ Bittensor not installed")
        print("   Install with: pip install bittensor==9.7.0")
        return False

def check_btcli_available():
    """Check if btcli command is available"""
    print("🔍 Checking btcli availability...")
    
    try:
        result = subprocess.run(['btcli', '--help'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ btcli is available")
            return True
        else:
            print("❌ btcli not working properly")
            return False
    except FileNotFoundError:
        print("❌ btcli command not found")
        print("   Install with: pip install bittensor==9.7.0")
        return False

def list_available_wallets():
    """List available wallets"""
    print("🔍 Checking available wallets...")
    
    try:
        result = subprocess.run(['btcli', 'wallet', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Available wallets:")
            print(result.stdout)
            return True
        else:
            print("❌ Error listing wallets")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Error running btcli: {e}")
        return False

def create_wallet_if_needed():
    """Create a default wallet if none exists"""
    print("🔧 Setting up default wallet...")
    
    # Check if default wallet exists
    wallet_path = Path.home() / ".bittensor" / "wallets" / "default"
    coldkey_path = wallet_path / "coldkey"
    hotkey_path = wallet_path / "hotkeys" / "default"
    
    if not coldkey_path.exists():
        print("📝 Creating default coldkey...")
        try:
            result = subprocess.run([
                'btcli', 'wallet', 'create', 
                '--wallet.name', 'default',
                '--no_password'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Default coldkey created successfully")
            else:
                print("❌ Error creating coldkey:")
                print(result.stderr)
                return False
        except Exception as e:
            print(f"❌ Error creating coldkey: {e}")
            return False
    else:
        print("✅ Default coldkey already exists")
    
    if not hotkey_path.exists():
        print("📝 Creating default hotkey...")
        try:
            result = subprocess.run([
                'btcli', 'wallet', 'create',
                '--wallet.name', 'default',
                '--wallet.hotkey', 'default',
                '--no_password'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Default hotkey created successfully")
            else:
                print("❌ Error creating hotkey:")
                print(result.stderr)
                return False
        except Exception as e:
            print(f"❌ Error creating hotkey: {e}")
            return False
    else:
        print("✅ Default hotkey already exists")
    
    return True

def get_wallet_addresses():
    """Get wallet addresses"""
    print("🔍 Getting wallet addresses...")
    
    try:
        import bittensor as bt
        
        # Load default wallet
        wallet = bt.wallet(name='default', hotkey='default')
        
        if wallet.coldkey_file.exists_on_device() and wallet.hotkey_file.exists_on_device():
            coldkey_address = wallet.coldkey.ss58_address
            hotkey_address = wallet.hotkey.ss58_address
            
            print(f"✅ Coldkey address: {coldkey_address}")
            print(f"✅ Hotkey address: {hotkey_address}")
            
            return coldkey_address, hotkey_address
        else:
            print("❌ Wallet files not found")
            return None, None
            
    except Exception as e:
        print(f"❌ Error getting wallet addresses: {e}")
        return None, None

def check_wallet_balance():
    """Check wallet balance"""
    print("🔍 Checking wallet balance...")
    
    try:
        import bittensor as bt
        
        wallet = bt.wallet(name='default', hotkey='default')
        subtensor = bt.subtensor(network='finney')
        
        # Check coldkey balance
        coldkey_balance = subtensor.get_balance(wallet.coldkey.ss58_address)
        print(f"💰 Coldkey balance: {coldkey_balance} TAO")
        
        # Check if registered on subnet 30
        metagraph = subtensor.metagraph(netuid=30)
        
        if wallet.hotkey.ss58_address in metagraph.hotkeys:
            hotkey_index = metagraph.hotkeys.index(wallet.hotkey.ss58_address)
            stake = metagraph.S[hotkey_index]
            print(f"✅ Registered on subnet 30 with stake: {stake} TAO")
        else:
            print("⚠️  Not registered on subnet 30")
            print("   Registration requires some TAO balance")
            
        return float(coldkey_balance)
        
    except Exception as e:
        print(f"❌ Error checking balance: {e}")
        return 0.0

def update_wallet_config(coldkey_address, hotkey_address):
    """Update wallet configuration file"""
    print("📝 Updating wallet configuration...")
    
    config_path = "config/wallet_config.py"
    
    try:
        # Read current config
        with open(config_path, 'r') as f:
            config_content = f.read()
        
        # Update addresses
        config_content = config_content.replace(
            "'coldkey_address': '5CLxq9EfmaJFxVzbskHmye1ybv7bn7gQi7WJDBWJdL7Jmnjs'",
            f"'coldkey_address': '{coldkey_address}'"
        )
        config_content = config_content.replace(
            "'hotkey_address': '5CUpnAdsPwn2AP1G7oV4szeGwqcH8JydPFSQFAbvFJ5BhRE6'",
            f"'hotkey_address': '{hotkey_address}'"
        )
        
        # Write updated config
        with open(config_path, 'w') as f:
            f.write(config_content)
            
        print("✅ Wallet configuration updated")
        return True
        
    except Exception as e:
        print(f"❌ Error updating configuration: {e}")
        return False

def main():
    print("🚀 BITTENSOR WALLET SETUP")
    print("=" * 50)
    
    # Check Bittensor installation
    if not check_bittensor_installation():
        print("\n❌ Please install Bittensor first:")
        print("   pip install bittensor==9.7.0")
        return
    
    # Check btcli
    if not check_btcli_available():
        print("\n❌ btcli not available. Please reinstall Bittensor.")
        return
    
    # List existing wallets
    list_available_wallets()
    
    # Create wallet if needed
    if not create_wallet_if_needed():
        print("\n❌ Failed to create wallet")
        return
    
    # Get wallet addresses
    coldkey_address, hotkey_address = get_wallet_addresses()
    
    if not coldkey_address or not hotkey_address:
        print("\n❌ Failed to get wallet addresses")
        return
    
    # Check balance
    balance = check_wallet_balance()
    
    # Update configuration
    if update_wallet_config(coldkey_address, hotkey_address):
        print("\n✅ Wallet setup completed successfully!")
        print(f"   Coldkey: {coldkey_address}")
        print(f"   Hotkey: {hotkey_address}")
        print(f"   Balance: {balance} TAO")
        
        if balance < 1.0:
            print("\n⚠️  WARNING: Low TAO balance")
            print("   You may need TAO to register on subnet 30")
            print("   Get TAO from exchanges or faucets")
        
        print("\n🎯 Next steps:")
        print("   1. Run: python3 scripts/get_predictions_improved.py")
        print("   2. If no live predictions, it will show simulation data")
        print("   3. Run: python3 scripts/analyze_consensus.py")
        
    else:
        print("\n❌ Failed to update wallet configuration")

if __name__ == "__main__":
    main()
