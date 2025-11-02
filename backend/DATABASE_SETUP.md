# Database Setup Guide

## PostgreSQL Setup

### Option 1: Using Existing PostgreSQL Installation

1. **Check if PostgreSQL is running:**
   ```bash
   # On Windows (PowerShell)
   Get-Service -Name postgresql*
   ```

2. **Connect to PostgreSQL:**
   ```bash
   psql -U postgres
   ```

3. **Create the database:**
   ```sql
   CREATE DATABASE finsage;
   ```

4. **Update your `.env` file:**
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/finsage
   ```
   
   Replace `YOUR_PASSWORD` with your actual PostgreSQL password.

### Option 2: Reset PostgreSQL Password

If you don't know your PostgreSQL password:

1. **Edit PostgreSQL configuration** (find `pg_hba.conf`):
   - Default location on Windows: `C:\Program Files\PostgreSQL\<version>\data\pg_hba.conf`
   - Change `md5` to `trust` temporarily for localhost:
   ```
   # IPv4 local connections:
   host    all             all             127.0.0.1/32            trust
   ```

2. **Restart PostgreSQL service:**
   ```bash
   # Windows (PowerShell as Administrator)
   Restart-Service postgresql*
   ```

3. **Connect without password and set new password:**
   ```bash
   psql -U postgres
   ```
   ```sql
   ALTER USER postgres WITH PASSWORD 'your_new_password';
   ```

4. **Revert `pg_hba.conf`** back to `md5` for security

5. **Update `.env` with new password**

### Option 3: Use SQLite for Development (Simpler)

If you want to skip PostgreSQL setup for now, you can use SQLite:

1. **Update `backend/app/config.py`:**
   Change the default `DATABASE_URL`:
   ```python
   DATABASE_URL: str = "sqlite:///./finsage.db"
   ```

2. **Update `backend/app/database.py`:**
   Change the engine creation:
   ```python
   from sqlalchemy import create_engine
   engine = create_engine(
       settings.DATABASE_URL,
       connect_args={"check_same_thread": False}  # Only for SQLite
   )
   ```

### Quick Check: Test Database Connection

Test your connection from Python:
```python
from app.config import settings
from sqlalchemy import create_engine, text

try:
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("✅ Database connection successful!")
except Exception as e:
    print(f"❌ Database connection failed: {e}")
```

