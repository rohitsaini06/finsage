# FinSage Backend

Real-Time Financial Due Diligence Copilot - Backend API

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note for Python 3.13 on Windows:** If you encounter build errors, try installing in this order:
1. numpy and pandas (for pandas build errors):
```bash
pip install numpy pandas
pip install -r requirements.txt
```

2. psycopg2-binary (for PostgreSQL adapter):
```bash
pip install "psycopg2-binary>=2.9.11"
pip install -r requirements.txt
```

3. Set up PostgreSQL database:
```bash
createdb finsage
```

4. Copy `.env.example` to `.env` and configure:
```bash
cp .env.example .env
```

5. Start LM Studio locally and ensure it's running on `http://localhost:1234/v1`

6. Run the FastAPI server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

