#!/usr/bin/env python3
"""
Consensus Analysis Script
Analyzes stored predictions to identify strong betting signals
"""

import sqlite3
import os
from datetime import datetime, timedelta
from collections import defaultdict

def connect_to_database():
    """Connect to the validator database"""
    db_path = os.path.join("bettensor", "validator", "state", "validator.db")
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        return None
    
    return sqlite3.connect(db_path)

def get_recent_predictions(hours=24):
    """Get predictions from the last N hours"""
    conn = connect_to_database()
    if not conn:
        return []
    
    cursor = conn.cursor()
    
    # Get predictions from last N hours
    since_time = datetime.now() - timedelta(hours=hours)
    
    cursor.execute('''
        SELECT prediction_id, game_id, miner_uid, miner_hotkey, prediction_date,
               predicted_outcome, predicted_odds, wager, team_a, team_b,
               team_a_odds, team_b_odds, tie_odds, sport, league
        FROM predictions 
        WHERE prediction_date >= ?
        ORDER BY prediction_date DESC
    ''', (since_time,))
    
    predictions = []
    for row in cursor.fetchall():
        predictions.append({
            'prediction_id': row[0],
            'game_id': row[1],
            'miner_uid': row[2],
            'miner_hotkey': row[3],
            'prediction_date': row[4],
            'predicted_outcome': row[5],
            'predicted_odds': row[6],
            'wager': row[7],
            'team_a': row[8],
            'team_b': row[9],
            'team_a_odds': row[10],
            'team_b_odds': row[11],
            'tie_odds': row[12],
            'sport': row[13],
            'league': row[14]
        })
    
    conn.close()
    return predictions

def analyze_game_consensus(game_predictions):
    """Analyze consensus for a single game"""
    if not game_predictions:
        return None
    
    total_predictions = len(game_predictions)
    outcomes = defaultdict(lambda: {'count': 0, 'total_wager': 0, 'odds': []})
    total_wager = 0
    
    # Aggregate data
    for pred in game_predictions:
        outcome = pred['predicted_outcome']
        wager = pred['wager'] or 0
        odds = pred['predicted_odds'] or 0
        
        outcomes[outcome]['count'] += 1
        outcomes[outcome]['total_wager'] += wager
        outcomes[outcome]['odds'].append(odds)
        total_wager += wager
    
    # Calculate consensus metrics
    consensus_data = {}
    for outcome, data in outcomes.items():
        percentage = (data['count'] / total_predictions) * 100
        wager_percentage = (data['total_wager'] / total_wager) * 100 if total_wager > 0 else 0
        avg_odds = sum(data['odds']) / len(data['odds']) if data['odds'] else 0
        
        consensus_data[outcome] = {
            'count': data['count'],
            'percentage': percentage,
            'total_wager': data['total_wager'],
            'wager_percentage': wager_percentage,
            'avg_odds': avg_odds
        }
    
    # Find the strongest consensus
    strongest_outcome = max(consensus_data.keys(), key=lambda x: consensus_data[x]['percentage'])
    strongest_percentage = consensus_data[strongest_outcome]['percentage']
    
    # Determine signal strength
    if strongest_percentage >= 70:
        signal_strength = "🟢 VERY STRONG"
        confidence = "HIGH"
    elif strongest_percentage >= 60:
        signal_strength = "🟢 STRONG"
        confidence = "HIGH"
    elif strongest_percentage >= 50:
        signal_strength = "🟡 MODERATE"
        confidence = "MEDIUM"
    elif strongest_percentage >= 40:
        signal_strength = "🟡 WEAK"
        confidence = "LOW"
    else:
        signal_strength = "🔴 NO CONSENSUS"
        confidence = "VERY LOW"
    
    return {
        'total_predictions': total_predictions,
        'total_wager': total_wager,
        'outcomes': consensus_data,
        'strongest_outcome': strongest_outcome,
        'strongest_percentage': strongest_percentage,
        'signal_strength': signal_strength,
        'confidence': confidence
    }

def display_consensus_signals(predictions):
    """Display consensus signals for all games"""
    print("📊 CONSENSUS BETTING SIGNALS")
    print("=" * 70)
    
    if not predictions:
        print("❌ No predictions found")
        return
    
    # Group predictions by game
    games = defaultdict(list)
    for pred in predictions:
        games[pred['game_id']].append(pred)
    
    print(f"🎮 Found predictions for {len(games)} games\n")
    
    # Analyze each game
    strong_signals = []
    
    for game_id, game_preds in games.items():
        # Get game info from first prediction
        first_pred = game_preds[0]
        
        print(f"🏆 {first_pred['team_a']} vs {first_pred['team_b']}")
        sport = (first_pred['sport'] or 'UNKNOWN').upper()
        league = first_pred['league'] or 'UNKNOWN'
        print(f"   🏷️  {sport} - {league}")
        print(f"   🆔 Game ID: {game_id}")
        print(f"   📊 {len(game_preds)} predictions from {len(set(p['miner_hotkey'] for p in game_preds))} unique miners")
        
        consensus = analyze_game_consensus(game_preds)
        
        if consensus:
            print(f"   💰 Total wagered: ${consensus['total_wager']:.2f}")
            print(f"   🎯 CONSENSUS: {consensus['strongest_outcome']} ({consensus['signal_strength']} - {consensus['strongest_percentage']:.1f}%)")
            print(f"   🔍 Confidence: {consensus['confidence']}")
            
            # Show breakdown
            print("   📈 Breakdown:")
            for outcome, data in sorted(consensus['outcomes'].items(), key=lambda x: x[1]['percentage'], reverse=True):
                print(f"      {outcome}: {data['count']} votes ({data['percentage']:.1f}%) | "
                      f"${data['total_wager']:.0f} ({data['wager_percentage']:.1f}%) | "
                      f"Avg odds: {data['avg_odds']:.2f}")
            
            # Track strong signals
            if consensus['strongest_percentage'] >= 60:
                strong_signals.append({
                    'game': f"{first_pred['team_a']} vs {first_pred['team_b']}",
                    'sport': first_pred['sport'] or 'UNKNOWN',
                    'league': first_pred['league'] or 'UNKNOWN',
                    'outcome': consensus['strongest_outcome'],
                    'percentage': consensus['strongest_percentage'],
                    'signal_strength': consensus['signal_strength'],
                    'avg_odds': consensus['outcomes'][consensus['strongest_outcome']]['avg_odds'],
                    'total_wager': consensus['total_wager']
                })
        
        print()
    
    # Display summary of strong signals
    if strong_signals:
        print("🚨 STRONG CONSENSUS SIGNALS (60%+ agreement)")
        print("=" * 70)
        
        for signal in sorted(strong_signals, key=lambda x: x['percentage'], reverse=True):
            print(f"🎯 {signal['game']} ({signal['sport'].upper()}/{signal['league']})")
            print(f"   Prediction: {signal['outcome']} at {signal['avg_odds']:.2f} odds")
            print(f"   Strength: {signal['signal_strength']} ({signal['percentage']:.1f}%)")
            print(f"   Total wagered: ${signal['total_wager']:.2f}")
            print()
    else:
        print("⚠️  No strong consensus signals found (60%+ agreement)")

def show_miner_activity():
    """Show miner activity statistics"""
    conn = connect_to_database()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    print("\n👥 MINER ACTIVITY")
    print("=" * 50)
    
    # Most active miners
    cursor.execute('''
        SELECT miner_hotkey, COUNT(*) as prediction_count, 
               SUM(wager) as total_wager, AVG(predicted_odds) as avg_odds
        FROM predictions 
        WHERE prediction_date >= datetime('now', '-24 hours')
        GROUP BY miner_hotkey
        ORDER BY prediction_count DESC
        LIMIT 10
    ''')
    
    miners = cursor.fetchall()
    
    if miners:
        print("🏆 Most Active Miners (Last 24h):")
        for i, (hotkey, count, total_wager, avg_odds) in enumerate(miners, 1):
            display_hotkey = f"{hotkey[:10]}...{hotkey[-6:]}" if len(hotkey) > 20 else hotkey
            print(f"   {i:2d}. {display_hotkey}: {count} predictions | "
                  f"${total_wager or 0:.0f} wagered | Avg odds: {avg_odds or 0:.2f}")
    else:
        print("   No miner activity in the last 24 hours")
    
    # Recent activity timeline
    cursor.execute('''
        SELECT DATE(prediction_date) as date, COUNT(*) as predictions, 
               COUNT(DISTINCT miner_hotkey) as unique_miners
        FROM predictions 
        WHERE prediction_date >= datetime('now', '-7 days')
        GROUP BY DATE(prediction_date)
        ORDER BY date DESC
    ''')
    
    timeline = cursor.fetchall()
    
    if timeline:
        print("\n📅 Recent Activity:")
        for date, pred_count, miner_count in timeline:
            print(f"   {date}: {pred_count} predictions from {miner_count} miners")
    
    conn.close()

def main():
    print("🔍 BETTENSOR CONSENSUS ANALYZER")
    print("=" * 70)
    
    # Get recent predictions
    predictions = get_recent_predictions(hours=24)
    
    if not predictions:
        print("❌ No predictions found in the last 24 hours")
        print("   Run get_predictions.py to extract predictions first")
        return
    
    print(f"📈 Analyzing {len(predictions)} predictions from the last 24 hours\n")
    
    # Display consensus signals
    display_consensus_signals(predictions)
    
    # Show miner activity
    show_miner_activity()
    
    print("\n✅ Analysis complete!")

if __name__ == "__main__":
    main()
