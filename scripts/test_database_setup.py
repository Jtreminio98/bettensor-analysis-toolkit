#!/usr/bin/env python3
"""
Database Setup Test Script
Tests database creation and basic operations without full bittensor dependencies
"""

import sqlite3
import os
from datetime import datetime

def create_database():
    """Create and test the validator database"""
    print("🔧 Setting up validator database...")
    
    # Create database path
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(project_root, "data", "bettensor", "validator", "state")
    os.makedirs(db_dir, exist_ok=True)
    db_path = os.path.join(db_dir, "validator.db")
    
    print(f"📂 Database path: {db_path}")
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                prediction_id TEXT PRIMARY KEY,
                game_id TEXT NOT NULL,
                miner_uid INTEGER NOT NULL,
                miner_hotkey TEXT,
                prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                predicted_outcome TEXT,
                predicted_odds REAL,
                wager REAL,
                team_a TEXT,
                team_b TEXT,
                team_a_odds REAL,
                team_b_odds REAL,
                tie_odds REAL,
                outcome TEXT,
                sport TEXT,
                league TEXT,
                game_date TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create games table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                game_id TEXT PRIMARY KEY,
                team_a TEXT NOT NULL,
                team_b TEXT NOT NULL,
                sport TEXT,
                league TEXT,
                game_date TIMESTAMP,
                status TEXT DEFAULT 'upcoming',
                final_outcome TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create miners table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS miners (
                miner_uid INTEGER PRIMARY KEY,
                hotkey TEXT UNIQUE NOT NULL,
                coldkey TEXT,
                stake REAL DEFAULT 0.0,
                is_active BOOLEAN DEFAULT 1,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        print("✅ Database tables created successfully")
        
        # Test inserting sample data
        print("\n🧪 Testing sample data insertion...")
        
        # Insert sample game
        sample_game = {
            'game_id': 'TEST_GAME_001',
            'team_a': 'Team A',
            'team_b': 'Team B',
            'sport': 'football',
            'league': 'NFL',
            'game_date': datetime.now(),
            'status': 'upcoming'
        }
        
        cursor.execute('''
            INSERT OR REPLACE INTO games 
            (game_id, team_a, team_b, sport, league, game_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (sample_game['game_id'], sample_game['team_a'], sample_game['team_b'],
              sample_game['sport'], sample_game['league'], sample_game['game_date'],
              sample_game['status']))
        
        # Insert sample miner
        sample_miner = {
            'miner_uid': 1,
            'hotkey': '5CUpnAdsPwn2AP1G7oV4szeGwqcH8JydPFSQFAbvFJ5BhRE6',  # Your hotkey
            'coldkey': '5CLxq9EfmaJFxVzbskHmye1ybv7bn7gQi7WJDBWJdL7Jmnjs',   # Your coldkey
            'stake': 1000.0,
            'is_active': True
        }
        
        cursor.execute('''
            INSERT OR REPLACE INTO miners 
            (miner_uid, hotkey, coldkey, stake, is_active)
            VALUES (?, ?, ?, ?, ?)
        ''', (sample_miner['miner_uid'], sample_miner['hotkey'], sample_miner['coldkey'],
              sample_miner['stake'], sample_miner['is_active']))
        
        # Insert sample prediction
        sample_prediction = {
            'prediction_id': 'PRED_001',
            'game_id': 'TEST_GAME_001',
            'miner_uid': 1,
            'miner_hotkey': '5CUpnAdsPwn2AP1G7oV4szeGwqcH8JydPFSQFAbvFJ5BhRE6',
            'prediction_date': datetime.now(),
            'predicted_outcome': 'team_a',
            'predicted_odds': 1.85,
            'wager': 100.0,
            'team_a': 'Team A',
            'team_b': 'Team B',
            'team_a_odds': 1.85,
            'team_b_odds': 2.10,
            'tie_odds': 3.50
        }
        
        cursor.execute('''
            INSERT OR REPLACE INTO predictions 
            (prediction_id, game_id, miner_uid, miner_hotkey, prediction_date,
             predicted_outcome, predicted_odds, wager, team_a, team_b,
             team_a_odds, team_b_odds, tie_odds)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (sample_prediction['prediction_id'], sample_prediction['game_id'],
              sample_prediction['miner_uid'], sample_prediction['miner_hotkey'],
              sample_prediction['prediction_date'], sample_prediction['predicted_outcome'],
              sample_prediction['predicted_odds'], sample_prediction['wager'],
              sample_prediction['team_a'], sample_prediction['team_b'],
              sample_prediction['team_a_odds'], sample_prediction['team_b_odds'],
              sample_prediction['tie_odds']))
        
        conn.commit()
        print("✅ Sample data inserted successfully")
        
        # Test querying data
        print("\n📊 Testing data queries...")
        
        # Count records
        cursor.execute("SELECT COUNT(*) FROM predictions")
        prediction_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM games")
        game_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM miners")
        miner_count = cursor.fetchone()[0]
        
        print(f"  - Predictions: {prediction_count}")
        print(f"  - Games: {game_count}")
        print(f"  - Miners: {miner_count}")
        
        # Query recent predictions
        cursor.execute('''
            SELECT p.prediction_id, p.game_id, p.miner_hotkey, p.predicted_outcome, p.predicted_odds
            FROM predictions p
            ORDER BY p.prediction_date DESC
            LIMIT 5
        ''')
        
        recent_predictions = cursor.fetchall()
        if recent_predictions:
            print("\n🔍 Recent predictions:")
            for pred in recent_predictions:
                print(f"  - {pred[0]}: Game {pred[1]} by {pred[2][:10]}... -> {pred[3]} @ {pred[4]}")
        
        conn.close()
        
        return {
            'status': 'success',
            'db_path': db_path,
            'predictions': prediction_count,
            'games': game_count,
            'miners': miner_count
        }
        
    except Exception as e:
        print(f"❌ Database error: {str(e)}")
        return {
            'status': 'error',
            'error': str(e)
        }

def main():
    print("🧪 VALIDATOR DATABASE TEST")
    print("=" * 50)
    
    results = create_database()
    
    print("\n📋 RESULTS:")
    print("=" * 50)
    
    if results['status'] == 'success':
        print("✅ Database setup completed successfully!")
        print(f"📂 Database location: {results['db_path']}")
        print(f"📊 Records - Predictions: {results['predictions']}, Games: {results['games']}, Miners: {results['miners']}")
        print("\n💡 Next steps:")
        print("  1. The database schema is now ready")
        print("  2. You can use this database with the full validator")
        print("  3. The prediction table structure matches the expected format")
    else:
        print(f"❌ Database setup failed: {results['error']}")
    
    return results

if __name__ == "__main__":
    main()
