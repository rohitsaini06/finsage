"""
Test database connection script
Run this to debug database connection issues: python test_db_connection.py
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load .env file
load_dotenv()

# Get DATABASE_URL
database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/finsage")

print("=" * 60)
print("Database Connection Test")
print("=" * 60)
print(f"\n1. .env file location: {os.path.abspath('.env')}")
print(f"   .env file exists: {os.path.exists('.env')}")

print(f"\n2. DATABASE_URL from environment:")
if '@' in database_url:
    # Hide password for security
    parts = database_url.split('@')
    if len(parts) == 2:
        user_part = parts[0].split('//')[1] if '//' in parts[0] else parts[0]
        safe_url = f"postgresql://{user_part.split(':')[0]}:****@{parts[1]}"
    else:
        safe_url = "..." + database_url[-30:]
else:
    safe_url = database_url
print(f"   {safe_url}")

print(f"\n3. Connection string details:")
try:
    # Parse connection string
    if database_url.startswith("postgresql://"):
        url_parts = database_url.replace("postgresql://", "").split("@")
        if len(url_parts) == 2:
            creds = url_parts[0].split(":")
            host_db = url_parts[1].split("/")
            host_port = host_db[0].split(":")
            
            print(f"   Username: {creds[0]}")
            print(f"   Password: {'*' * len(creds[1]) if len(creds) > 1 else 'NOT SET'}")
            print(f"   Host: {host_port[0]}")
            print(f"   Port: {host_port[1] if len(host_port) > 1 else '5432'}")
            print(f"   Database: {host_db[1] if len(host_db) > 1 else 'NOT SET'}")
except Exception as e:
    print(f"   Error parsing URL: {e}")

print(f"\n4. Testing connection...")
try:
    engine = create_engine(database_url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.fetchone()[0]
        print(f"   ✅ Connection successful!")
        print(f"   PostgreSQL version: {version.split(',')[0]}")
        
        # Test database exists
        result = conn.execute(text("SELECT current_database()"))
        db_name = result.fetchone()[0]
        print(f"   Current database: {db_name}")
        
except Exception as e:
    error_str = str(e)
    print(f"   ❌ Connection failed: {error_str}")
    
    if "password authentication failed" in error_str.lower():
        print("\n   💡 Suggestions:")
        print("      - Verify password with: psql -U postgres")
        print("      - Try resetting password:")
        print("        ALTER USER postgres WITH PASSWORD 'your_password';")
        print("      - Check for whitespace in .env file")
        print("      - Try: DATABASE_URL=postgresql://postgres:password@127.0.0.1:5432/finsage")
    elif "could not connect" in error_str.lower() or "connection refused" in error_str.lower():
        print("\n   💡 Suggestions:")
        print("      - Ensure PostgreSQL service is running")
        print("      - Check if port 5432 is correct")
        print("      - Try using 127.0.0.1 instead of localhost")
    elif "does not exist" in error_str.lower():
        print("\n   💡 Suggestions:")
        print("      - Create database: CREATE DATABASE finsage;")

print("\n" + "=" * 60)

