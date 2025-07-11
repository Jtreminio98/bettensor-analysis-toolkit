#!/usr/bin/env python3
"""
Test Network Connection Script
Tests connection to Bettensor subnet and basic miner communication
"""

import asyncio
import sys
import os
from datetime import datetime
from typing import Optional, Dict, Any
import traceback

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import bittensor as bt
    from pydantic import BaseModel, Field
    BITTENSOR_AVAILABLE = True
except ImportError as e:
    print(f"❌ Bittensor not available: {e}")
    BITTENSOR_AVAILABLE = False

# Simplified synapse for testing
class GameData(bt.Synapse if BITTENSOR_AVAILABLE else object):
    """Synapse for requesting game data and predictions from miners"""
    
    # Request fields
    sport: Optional[str] = Field(default=None, description="Filter by sport type")
    league: Optional[str] = Field(default=None, description="Filter by league")
    game_date: Optional[str] = Field(default=None, description="Filter by date (YYYY-MM-DD)")
    
    # Response fields
    prediction_dict: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Dictionary of predictions"
    )

async def test_bettensor_connection():
    """Test connection to Bettensor network"""
    
    if not BITTENSOR_AVAILABLE:
        print("❌ Cannot test: Bittensor not installed")
        print("   Install with: pip install bittensor==9.7.0")
        return False
    
    print("🧪 BETTENSOR NETWORK CONNECTION TEST")
    print("=" * 50)
    
    try:
        # Load configuration
        try:
            from config.wallet_config import WALLET_CONFIG, NETWORK_CONFIG
            wallet_name = WALLET_CONFIG['coldkey_name']
            hotkey_name = WALLET_CONFIG['hotkey_name']
            network = NETWORK_CONFIG['network']
            netuid = NETWORK_CONFIG['netuid']
        except ImportError:
            print("⚠️  No config found, using defaults")
            wallet_name = 'default'
            hotkey_name = 'default'
            network = 'finney'
            netuid = 30  # Bettensor subnet
        
        print(f"🔧 Configuration:")
        print(f"   Wallet: {wallet_name}/{hotkey_name}")
        print(f"   Network: {network}")
        print(f"   Subnet: {netuid}")
        print()
        
        # Step 1: Initialize wallet
        print("1️⃣ Initializing wallet...")
        try:
            wallet = bt.wallet(name=wallet_name, hotkey=hotkey_name)
            print(f"   ✅ Wallet loaded: {wallet.name}/{wallet.hotkey_str}")
        except Exception as e:
            print(f"   ❌ Wallet error: {e}")
            return False
        
        # Step 2: Connect to network
        print("\n2️⃣ Connecting to Bittensor network...")
        try:
            subtensor = bt.subtensor(network=network)
            print(f"   ✅ Connected to: {subtensor.network}")
        except Exception as e:
            print(f"   ❌ Network error: {e}")
            return False
        
        # Step 3: Get metagraph
        print(f"\n3️⃣ Loading subnet {netuid} metagraph...")
        try:
            metagraph = subtensor.metagraph(netuid=netuid)
            print(f"   ✅ Subnet {netuid} has {len(metagraph.hotkeys)} registered miners")
        except Exception as e:
            print(f"   ❌ Metagraph error: {e}")
            return False
        
        # Step 4: Check for active miners
        print(f"\n4️⃣ Scanning for active miners...")
        active_miners = []
        for i, neuron in enumerate(metagraph.neurons):
            if neuron.axon_info.ip != "0.0.0.0" and neuron.axon_info.port != 0:
                active_miners.append({
                    'uid': i,
                    'hotkey': neuron.hotkey,
                    'ip': neuron.axon_info.ip,
                    'port': neuron.axon_info.port,
                    'stake': float(neuron.stake) if hasattr(neuron, 'stake') else 0.0
                })
        
        print(f"   ✅ Found {len(active_miners)} active miners")
        
        if len(active_miners) == 0:
            print("   ⚠️  No active miners found - this is the likely cause of your issue!")
            print("   💡 Possible reasons:")
            print("      - Wrong subnet (ensure you're on subnet 30)")
            print("      - Miners are offline")
            print("      - Network synchronization issues")
            return False
        
        # Show top miners by stake
        active_miners.sort(key=lambda x: x['stake'], reverse=True)
        print(f"\n   🏆 Top active miners:")
        for i, miner in enumerate(active_miners[:5]):
            print(f"      {i+1}. UID {miner['uid']}: {miner['hotkey'][:10]}... (stake: {miner['stake']:.2f})")
        
        # Step 5: Test dendrite connection
        print(f"\n5️⃣ Testing dendrite communication...")
        try:
            dendrite = bt.dendrite(wallet=wallet)
            print(f"   ✅ Dendrite initialized")
        except Exception as e:
            print(f"   ❌ Dendrite error: {e}")
            return False
        
        # Step 6: Test simple query
        print(f"\n6️⃣ Testing miner query (sample of 3 miners)...")
        test_miners = active_miners[:3]
        
        # Create test synapse
        synapse = GameData(
            sport=None,
            league=None,
            game_date=datetime.now().strftime("%Y-%m-%d")
        )
        
        responses_received = 0
        
        for miner in test_miners:
            try:
                print(f"   📡 Querying miner {miner['uid']} ({miner['hotkey'][:10]}...)...")
                
                # Get the axon for this miner
                axon = metagraph.axons[miner['uid']]
                
                # Query single miner
                response = await dendrite(
                    axons=[axon],
                    synapse=synapse,
                    deserialize=True,
                    timeout=10
                )
                
                if response and len(response) > 0 and response[0] is not None:
                    responses_received += 1
                    resp = response[0]
                    print(f"      ✅ Response received!")
                    
                    # Check response structure
                    if hasattr(resp, 'prediction_dict'):
                        pred_count = len(resp.prediction_dict) if resp.prediction_dict else 0
                        print(f"         Predictions: {pred_count}")
                    else:
                        print(f"         Response type: {type(resp)}")
                        
                else:
                    print(f"      ⚠️  No response")
                    
            except Exception as e:
                print(f"      ❌ Query error: {e}")
        
        print(f"\n📊 Test Results:")
        print(f"   Miners queried: {len(test_miners)}")
        print(f"   Responses received: {responses_received}")
        print(f"   Success rate: {(responses_received/len(test_miners)*100):.1f}%")
        
        if responses_received > 0:
            print(f"\n🎉 SUCCESS! Your connection to Bettensor is working!")
            print(f"   The issue may be that miners don't have current predictions.")
            return True
        else:
            print(f"\n⚠️  No miners responded. Possible issues:")
            print(f"   1. Miners are not implementing the GameData synapse correctly")
            print(f"   2. Network latency or timeout issues") 
            print(f"   3. Wallet not properly registered")
            print(f"   4. Incorrect synapse format")
            return False
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        print(f"   Traceback: {traceback.format_exc()}")
        return False

async def main():
    success = await test_bettensor_connection()
    
    if success:
        print(f"\n✅ Network test passed! Your configuration should work.")
        print(f"   Try running: python scripts/get_predictions.py")
    else:
        print(f"\n❌ Network test failed. Please check the issues above.")
        print(f"   Common fixes:")
        print(f"   1. Ensure wallet is registered: btcli wallet list")
        print(f"   2. Check network: btcli subnet list")
        print(f"   3. Verify subnet 30 exists and has active miners")

if __name__ == "__main__":
    asyncio.run(main())
