#!/usr/bin/env python3
"""
Miner Prediction Query Script
Queries Bettensor miners for their sports betting predictions
"""

import asyncio
import sqlite3
import os
import sys
import json
import traceback
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import bittensor as bt
from pydantic import BaseModel, Field

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Define Bettensor Synapses based on the actual protocol
class TeamGamePrediction(BaseModel):
    """Individual prediction for a team game"""
    prediction_id: str = Field(description="Unique prediction identifier")
    game_id: str = Field(description="Game identifier")
    sport: str = Field(description="Sport type (e.g., football, basketball)")
    league: str = Field(description="League name (e.g., NFL, NBA)")
    team_a: str = Field(description="First team name")
    team_b: str = Field(description="Second team name")
    predicted_outcome: str = Field(description="Predicted outcome: team_a, team_b, or tie")
    predicted_odds: float = Field(description="Predicted odds for the outcome")
    wager: float = Field(description="Amount wagered on this prediction")
    team_a_odds: float = Field(description="Odds for team A")
    team_b_odds: float = Field(description="Odds for team B")
    tie_odds: Optional[float] = Field(default=None, description="Odds for tie")
    prediction_date: datetime = Field(description="When the prediction was made")
    outcome: Optional[str] = Field(default=None, description="Actual outcome (if known)")

class GameData(bt.Synapse):
    """Synapse for requesting game data and predictions from miners"""
    
    # Request fields
    sport: Optional[str] = Field(default=None, description="Filter by sport type")
    league: Optional[str] = Field(default=None, description="Filter by league")
    game_date: Optional[str] = Field(default=None, description="Filter by date (YYYY-MM-DD)")
    
    # Response fields
    prediction_dict: Optional[Dict[str, TeamGamePrediction]] = Field(
        default_factory=dict,
        description="Dictionary of predictions keyed by prediction_id"
    )
    
    gamedata_dict: Optional[Dict[str, Dict]] = Field(
        default_factory=dict,
        description="Dictionary of game data keyed by game_id"
    )
    
    def deserialize(self) -> Dict[str, Any]:
        """Deserialize the synapse response"""
        return {
            'predictions': self.prediction_dict or {},
            'games': self.gamedata_dict or {}
        }

def connect_to_database():
    """Connect to the validator database"""
    # Try to use config file, fallback to default
    try:
        from config.wallet_config import DATABASE_CONFIG
        db_path = DATABASE_CONFIG['db_path']
    except ImportError:
        db_path = os.path.join("data", "bettensor", "validator", "state", "validator.db")
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        print("   Run test_database_setup.py first to create the database")
        return None
    
    return sqlite3.connect(db_path)

def store_prediction(conn, prediction_data):
    """Store a prediction in the database"""
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO predictions 
        (prediction_id, game_id, miner_uid, miner_hotkey, prediction_date,
         predicted_outcome, predicted_odds, wager, team_a, team_b,
         team_a_odds, team_b_odds, tie_odds, sport, league)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        prediction_data['prediction_id'],
        prediction_data['game_id'],
        prediction_data['miner_uid'],
        prediction_data['miner_hotkey'],
        prediction_data['prediction_date'],
        prediction_data['predicted_outcome'],
        prediction_data['predicted_odds'],
        prediction_data['wager'],
        prediction_data['team_a'],
        prediction_data['team_b'],
        prediction_data['team_a_odds'],
        prediction_data['team_b_odds'],
        prediction_data['tie_odds'],
        prediction_data.get('sport', 'unknown'),
        prediction_data.get('league', 'unknown')
    ))
    
    conn.commit()

async def query_bittensor_miners():
    """Query Bittensor miners for predictions"""
    print("🔧 Initializing Bittensor connection...")
    
    try:
        # Load wallet configuration
        try:
            from config.wallet_config import WALLET_CONFIG, NETWORK_CONFIG
            wallet_name = WALLET_CONFIG['coldkey_name']
            hotkey_name = WALLET_CONFIG['hotkey_name']
            network = NETWORK_CONFIG['network']
            netuid = NETWORK_CONFIG['netuid']
        except ImportError:
            # Fallback to defaults - USE SUBNET 30 for Bettensor
            wallet_name = 'default'
            hotkey_name = 'default'
            network = 'finney'
            netuid = 30  # Bettensor subnet
        
        # Initialize wallet
        wallet = bt.wallet(name=wallet_name, hotkey=hotkey_name)
        print(f"🔑 Using wallet: {wallet.name}/{wallet.hotkey_str}")
        
        # Initialize subtensor
        subtensor = bt.subtensor(network=network)
        print(f"📡 Connected to network: {subtensor.network}")
        
        # Initialize dendrite and metagraph
        dendrite = bt.dendrite(wallet=wallet)
        metagraph = subtensor.metagraph(netuid=netuid)
        
        print(f"🌐 Found {len(metagraph.hotkeys)} miners in subnet {netuid}")
        
        # Get active miners
        active_miners = []
        for i, neuron in enumerate(metagraph.neurons):
            if neuron.axon_info.ip != "0.0.0.0" and neuron.axon_info.port != 0:
                active_miners.append({
                    'uid': i,
                    'hotkey': neuron.hotkey,
                    'ip': neuron.axon_info.ip,
                    'port': neuron.axon_info.port,
                    'axon': metagraph.axons[i]
                })
        
        print(f"✨ Found {len(active_miners)} active miners")
        
        if len(active_miners) == 0:
            print("⚠️ No active miners found")
            return await simulate_predictions()
        
        # Connect to database
        conn = connect_to_database()
        if not conn:
            return []
        
        # Query miners for predictions using proper Bettensor protocol
        print("\n🔍 Querying miners for predictions using Bettensor protocol...")
        predictions = []
        
        # Create the proper synapse for requesting game data
        synapse = GameData(
            sport=None,  # Get all sports
            league=None,  # Get all leagues
            game_date=datetime.now().strftime("%Y-%m-%d")  # Today's games
        )
        
        # Query miners in batches
        batch_size = 10
        total_responses = 0
        
        for i in range(0, len(active_miners), batch_size):
            batch = active_miners[i:i + batch_size]
            batch_axons = [miner['axon'] for miner in batch]
            
            print(f"  📡 Querying batch {i//batch_size + 1}: {len(batch)} miners...")
            
            try:
                # Query the batch of miners
                responses = await dendrite(
                    axons=batch_axons,
                    synapse=synapse,
                    deserialize=True,
                    timeout=15  # 15 second timeout
                )
                
                # Process responses
                for j, response in enumerate(responses):
                    miner = batch[j]
                    
                    if response is None:
                        print(f"    ⚠️  Miner {miner['uid']} ({miner['hotkey'][:10]}...): No response")
                        continue
                    
                    try:
                        # Check if miner responded with predictions
                        if hasattr(response, 'prediction_dict') and response.prediction_dict:
                            pred_count = len(response.prediction_dict)
                            print(f"    ✅ Miner {miner['uid']} ({miner['hotkey'][:10]}...): {pred_count} predictions")
                            total_responses += 1
                            
                            # Process each prediction
                            for pred_id, prediction in response.prediction_dict.items():
                                try:
                                    # Convert TeamGamePrediction to our format
                                    if isinstance(prediction, dict):
                                        pred_data = prediction
                                    else:
                                        pred_data = prediction.dict() if hasattr(prediction, 'dict') else prediction.__dict__
                                    
                                    # Ensure required fields
                                    prediction_record = {
                                        'prediction_id': pred_data.get('prediction_id', f"PRED_{miner['uid']}_{pred_id}"),
                                        'game_id': pred_data.get('game_id', f"GAME_{pred_id}"),
                                        'miner_uid': miner['uid'],
                                        'miner_hotkey': miner['hotkey'],
                                        'prediction_date': pred_data.get('prediction_date', datetime.now()),
                                        'predicted_outcome': pred_data.get('predicted_outcome', 'unknown'),
                                        'predicted_odds': pred_data.get('predicted_odds', 1.0),
                                        'wager': pred_data.get('wager', 0.0),
                                        'team_a': pred_data.get('team_a', 'Team A'),
                                        'team_b': pred_data.get('team_b', 'Team B'),
                                        'team_a_odds': pred_data.get('team_a_odds', 2.0),
                                        'team_b_odds': pred_data.get('team_b_odds', 2.0),
                                        'tie_odds': pred_data.get('tie_odds', 3.0),
                                        'sport': pred_data.get('sport', 'unknown'),
                                        'league': pred_data.get('league', 'unknown'),
                                        'outcome': pred_data.get('outcome')
                                    }
                                    
                                    # Store prediction
                                    store_prediction(conn, prediction_record)
                                    predictions.append(prediction_record)
                                    
                                except Exception as e:
                                    print(f"      ❌ Error processing prediction {pred_id}: {e}")
                                    
                        else:
                            print(f"    ⚠️  Miner {miner['uid']} ({miner['hotkey'][:10]}...): No predictions in response")
                            
                    except Exception as e:
                        print(f"    ❌ Error processing response from miner {miner['uid']}: {e}")
                        
            except Exception as e:
                print(f"  ❌ Error querying batch: {e}")
                print(f"     Traceback: {traceback.format_exc()}")
        
        conn.close()
        
        if total_responses == 0:
            print("\n⚠️  No miners responded with predictions. This could mean:")
            print("   1. Miners are not currently active or making predictions")
            print("   2. Network connectivity issues")
            print("   3. Incorrect subnet (ensure you're on subnet 30)")
            print("   4. Wallet registration issues")
            print("\n🎭 Falling back to simulation mode for demonstration...")
            return await simulate_predictions()
        
        print(f"\n✅ Successfully queried {total_responses} miners and extracted {len(predictions)} predictions")
        return predictions
        
        
    except ImportError as e:
        print(f"❌ Bittensor not available: {e}")
        print("   Install with: pip install bittensor==9.7.0")
        return await simulate_predictions()
    except Exception as e:
        print(f"❌ Error connecting to Bittensor network: {e}")
        print(f"   Traceback: {traceback.format_exc()}")
        return await simulate_predictions()

async def simulate_predictions():
    """Simulate getting predictions (fallback when bittensor is not available)"""
    print("🎭 Running in simulation mode...")
    
    conn = connect_to_database()
    if not conn:
        return []
    
    # Simulate multiple miners with different predictions
    simulated_miners = [
        {'uid': 101, 'hotkey': '5CUpnAdsPwn2AP1G7oV4szeGwqcH8JydPFSQFAbvFJ5BhRE6'},
        {'uid': 102, 'hotkey': '5DTestMiner1111111111111111111111111111111'},
        {'uid': 103, 'hotkey': '5DTestMiner2222222222222222222222222222222'},
        {'uid': 104, 'hotkey': '5DTestMiner3333333333333333333333333333333'},
        {'uid': 105, 'hotkey': '5DTestMiner4444444444444444444444444444444'},
    ]
    
    games = [
        {'id': 'NBA_2025_LAL_vs_BOS', 'team_a': 'Lakers', 'team_b': 'Celtics', 'sport': 'basketball', 'league': 'NBA'},
        {'id': 'NFL_2025_KC_vs_BUF', 'team_a': 'Chiefs', 'team_b': 'Bills', 'sport': 'football', 'league': 'NFL'},
        {'id': 'EPL_2025_MAN_vs_LIV', 'team_a': 'Manchester United', 'team_b': 'Liverpool', 'sport': 'soccer', 'league': 'EPL'},
    ]
    
    predictions = []
    
    for miner in simulated_miners:
        for game in games:
            # Simulate different prediction outcomes
            outcomes = ['team_a', 'team_b', 'tie']
            predicted_outcome = outcomes[miner['uid'] % 3]
            
            prediction = {
                'prediction_id': f"SIM_PRED_{miner['uid']}_{game['id']}",
                'game_id': game['id'],
                'miner_uid': miner['uid'],
                'miner_hotkey': miner['hotkey'],
                'prediction_date': datetime.now(),
                'predicted_outcome': predicted_outcome,
                'predicted_odds': 1.65 + (miner['uid'] % 10) * 0.1,
                'wager': 50.0 + (miner['uid'] % 5) * 25,
                'team_a': game['team_a'],
                'team_b': game['team_b'],
                'team_a_odds': 1.85,
                'team_b_odds': 2.10,
                'tie_odds': 3.50,
                'sport': game['sport'],
                'league': game['league']
            }
            
            store_prediction(conn, prediction)
            predictions.append(prediction)
            
            print(f"  📊 Miner {miner['uid']}: {game['team_a']} vs {game['team_b']} -> {predicted_outcome} @ {prediction['predicted_odds']}")
    
    conn.close()
    return predictions

def analyze_consensus(predictions: List[Dict]):
    """Analyze predictions to find consensus signals"""
    print("\n📈 ANALYZING CONSENSUS SIGNALS")
    print("=" * 50)
    
    if not predictions:
        print("❌ No predictions to analyze")
        return
    
    # Group predictions by game
    games = {}
    for pred in predictions:
        game_id = pred['game_id']
        if game_id not in games:
            games[game_id] = []
        games[game_id].append(pred)
    
    print(f"🎮 Found predictions for {len(games)} games:")
    
    for game_id, game_preds in games.items():
        print(f"\n🏆 Game: {game_id}")
        print(f"   📊 Total predictions: {len(game_preds)}")
        
        # Count outcomes
        outcomes = {}
        total_wager = 0
        
        for pred in game_preds:
            outcome = pred['predicted_outcome']
            wager = pred['wager']
            
            if outcome not in outcomes:
                outcomes[outcome] = {'count': 0, 'total_wager': 0, 'avg_odds': 0}
            
            outcomes[outcome]['count'] += 1
            outcomes[outcome]['total_wager'] += wager
            outcomes[outcome]['avg_odds'] += pred['predicted_odds']
            total_wager += wager
        
        # Calculate consensus
        print("   🔍 Predictions breakdown:")
        for outcome, data in outcomes.items():
            percentage = (data['count'] / len(game_preds)) * 100
            wager_percentage = (data['total_wager'] / total_wager) * 100
            avg_odds = data['avg_odds'] / data['count']
            
            print(f"     {outcome}: {data['count']} miners ({percentage:.1f}%) | "
                  f"${data['total_wager']:.0f} wagered ({wager_percentage:.1f}%) | "
                  f"Avg odds: {avg_odds:.2f}")
        
        # Identify consensus
        if outcomes:
            consensus_outcome = max(outcomes.keys(), key=lambda x: outcomes[x]['count'])
            consensus_percentage = (outcomes[consensus_outcome]['count'] / len(game_preds)) * 100
            
            if consensus_percentage >= 60:
                signal_strength = "🟢 STRONG"
            elif consensus_percentage >= 40:
                signal_strength = "🟡 MODERATE"
            else:
                signal_strength = "🔴 WEAK"
            
            print(f"   🎯 CONSENSUS: {consensus_outcome} ({signal_strength} - {consensus_percentage:.1f}%)")

async def main():
    print("🚀 BETTENSOR PREDICTION EXTRACTOR")
    print("=" * 50)
    
    # Query miners for predictions
    predictions = await query_bittensor_miners()
    
    if predictions:
        print(f"\n✅ Successfully extracted {len(predictions)} predictions")
        
        # Analyze consensus
        analyze_consensus(predictions)
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"predictions_extract_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(predictions, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {results_file}")
        
        # Show database stats
        conn = connect_to_database()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM predictions")
            total_predictions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(DISTINCT game_id) FROM predictions")
            unique_games = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(DISTINCT miner_hotkey) FROM predictions")
            unique_miners = cursor.fetchone()[0]
            
            print(f"📊 Database now contains:")
            print(f"   - {total_predictions} total predictions")
            print(f"   - {unique_games} unique games")
            print(f"   - {unique_miners} unique miners")
            
            conn.close()
    else:
        print("❌ No predictions extracted")

if __name__ == "__main__":
    asyncio.run(main())
