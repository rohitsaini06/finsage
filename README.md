# FinSage - Real-Time Financial Due Diligence Copilot

An AI-powered web application that automates financial document analysis with real-time updates using local LLMs via LM Studio.

## Features

- **Real-Time Document Analysis**: Automatically analyzes uploaded financial documents (PDF, Excel, CSV)
- **AI-Powered Insights**: Uses local LLM (via LM Studio) for risk, compliance, and summary analysis
- **Live Updates**: WebSocket-based real-time dashboard updates
- **RAG Query System**: Ask questions about documents using Retrieval-Augmented Generation
- **Alert System**: Automatic risk flagging with confidence scores
- **Modern UI**: Beautiful dashboard built with Next.js and TailwindCSS

## Architecture

- **Frontend**: Next.js 14 + React + TailwindCSS
- **Backend**: FastAPI (Python)
- **AI Integration**: LM Studio (local LLM)
- **Real-Time Framework**: Pathway (document change detection)
- **Database**: PostgreSQL
- **Storage**: Local file system (optional S3)

## Prerequisites

1. **PostgreSQL** (Optional for demo) - Database for storing documents and analyses
   - Can be configured later; app starts without it
2. **LM Studio** - Running locally with a model loaded (default: `http://localhost:1234/v1`)
3. **Python 3.13** - For backend (or 3.9+)
4. **Node.js 18+** - For frontend

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up PostgreSQL database:
```bash
createdb finsage
# Or using psql:
# psql -c "CREATE DATABASE finsage;"
```

5. Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

Edit `.env` and configure:
- `DATABASE_URL`: Your PostgreSQL connection string
- `LM_STUDIO_BASE_URL`: LM Studio API URL (default: `http://localhost:1234/v1`)
- `LM_STUDIO_MODEL`: Model name in LM Studio

6. Start LM Studio and load a model (Llama 3 or Mistral recommended)

7. Run the backend server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file (optional, defaults are set):
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. **Start LM Studio**: Ensure LM Studio is running with a model loaded
2. **Start Backend**: Run the FastAPI server
3. **Start Frontend**: Run the Next.js development server
4. **Upload Documents**: Use the dashboard to upload PDF, Excel, or CSV files
5. **View Analysis**: Documents are automatically analyzed for risks
6. **Query Documents**: Ask questions about uploaded documents
7. **Monitor Alerts**: View real-time risk flags and alerts

## API Endpoints

### Document Management
- `POST /api/upload` - Upload a financial document
- `GET /api/documents` - List all documents
- `GET /api/documents/{id}` - Get specific document

### Analysis
- `POST /api/analyze` - Analyze a document (risk/compliance/summary)
- `GET /api/analyze/{document_id}` - Get analyses for a document

### Query
- `POST /api/query` - Query documents using RAG
- `GET /api/query/examples` - Get example queries

### Alerts
- `GET /api/alerts` - Get all alerts (with optional filters)
- `POST /api/alerts/generate` - Generate alerts from analysis
- `PATCH /api/alerts/{id}/resolve` - Resolve an alert
- `GET /api/alerts/stats` - Get alert statistics

### WebSocket
- `WS /ws` - Real-time updates connection

## Project Structure

```
finsage-cursor2/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # Database models
│   │   ├── websocket_manager.py # WebSocket handling
│   │   ├── routers/             # API endpoints
│   │   │   ├── upload.py
│   │   │   ├── analyze.py
│   │   │   ├── query.py
│   │   │   ├── alerts.py
│   │   │   └── documents.py
│   │   └── services/            # Business logic
│   │       ├── lmstudio_service.py
│   │       ├── pathway_service.py
│   │       └── document_processor.py
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   ├── app/                     # Next.js app directory
│   ├── components/              # React components
│   ├── lib/                     # Utilities
│   ├── contexts/                # React contexts
│   └── package.json
└── README.md
```

## Configuration

### Backend Configuration (`.env`)

```env
DATABASE_URL=postgresql://user:password@localhost:5432/finsage
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=local-llm
PATHWAY_DATA_DIR=./pathway_data
UPLOAD_DIR=./uploads
```

### Frontend Configuration (`.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development

### Running Tests

Backend tests (to be implemented):
```bash
cd backend
pytest
```

Frontend tests (to be implemented):
```bash
cd frontend
npm test
```

## Troubleshooting

1. **LM Studio Connection Issues**: Ensure LM Studio is running and a model is loaded
2. **Database Connection**: Verify PostgreSQL is running and credentials are correct
3. **File Upload Errors**: Check that the `uploads` directory exists and is writable
4. **WebSocket Connection**: Ensure CORS is properly configured in backend

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

