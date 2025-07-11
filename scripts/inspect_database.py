#!/usr/bin/env python3
"""
Database Inspection Script
Examines the structure and content of the validator database
"""

import sqlite3
import os

def inspect_database():
    db_path = os.path.join("bettensor", "validator", "state", "validator.db")
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}")
        return
    
    print(f"🔍 Inspecting database: {db_path}")
    print("=" * 60)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print(f"📊 Found {len(tables)} tables:")
    for table in tables:
        print(f"  - {table[0]}")
    
    print("\n" + "=" * 60)
    
    # Examine each table
    for table in tables:
        table_name = table[0]
        print(f"\n📋 Table: {table_name}")
        print("-" * 40)
        
        # Get table schema
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        print("Columns:")
        for col in columns:
            col_id, name, data_type, not_null, default, pk = col
            nullable = "NOT NULL" if not_null else "NULL"
            primary = "PRIMARY KEY" if pk else ""
            default_val = f"DEFAULT {default}" if default else ""
            print(f"  {name}: {data_type} {nullable} {default_val} {primary}".strip())
        
        # Get row count
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        print(f"\nRows: {row_count}")
        
        # Show sample data if rows exist
        if row_count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            rows = cursor.fetchall()
            print("\nSample data:")
            for i, row in enumerate(rows, 1):
                print(f"  Row {i}: {row}")
    
    # Show relationships/foreign keys if any
    print("\n" + "=" * 60)
    print("🔗 Foreign Key Constraints:")
    
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA foreign_key_list({table_name})")
        fks = cursor.fetchall()
        if fks:
            print(f"\n{table_name}:")
            for fk in fks:
                print(f"  - {fk[3]} -> {fk[2]}.{fk[4]}")
        else:
            print(f"\n{table_name}: No foreign keys")
    
    conn.close()
    print("\n✅ Database inspection complete!")

if __name__ == "__main__":
    inspect_database()
