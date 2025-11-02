# Quick Start Guide

## Quick Setup (Without Database)

### 1. Backend Setup (Quick)

```bash
cd backend

# Install dependencies
python -m pip install -r requirements.txt

# Create .env file (optional if database not configured)
# The app will work without PostgreSQL for testing

# Start server (will work even without database)
uvicorn app.main:app --reload
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 3. LM Studio Setup

1. Open LM Studio
2. Download/load a model (e.g., deepseek-r1-0528-qwen3-8b)
3. Go to "Local Server" tab
4. Click "Start Server"
5. Verify it's running on `http://localhost:1234/v1`

### 4. Access the App

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Testing Without Database

The app will start without PostgreSQL, but:
- **Upload works**: Files are processed
- **Analysis works**: LM Studio integration works
- **No persistence**: Analyses won't be saved to database

## Full Setup with Database

See `backend/DATABASE_SETUP.md` for PostgreSQL configuration.

## Troubleshooting

### "No document provided" Error
- Check LM Studio is running
- Verify model name in `.env`: `LM_STUDIO_MODEL=deepseek/deepseek-r1-0528-qwen3-8b`
- Check server logs for extraction messages

### PDF Extraction Issues
- Install: `python -m pip install pypdf`
- Restart server

### Database Connection Issues
- App still works without database
- See `backend/test_db_connection.py` for diagnostics

