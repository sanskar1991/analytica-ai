# Analytica AI

> **LLM Conversational Analytics Platform** - Upload datasets, auto-profile them, and chat with your data using free/local LLMs.

Analytica AI is a powerful analytics platform that allows you to upload CSV/Excel files, automatically profile them, build a metadata layer, and interact with your datasets through natural language conversations. Get plain-English answers, computed statistics, and visualizations—all powered by local LLMs via Ollama.

## ✨ Features

- **📊 Dataset Upload & Profiling**: Upload CSV/Excel files with automatic profiling and metadata extraction
- **💬 Conversational Analytics**: Chat with your datasets using natural language queries
- **🔍 Intelligent Metadata Layer**: Automatic column profiling, semantic type inference, and dataset summarization
- **📈 Data Visualization**: Generate charts (line, bar, scatter, histogram, box plots) using Plotly/Matplotlib
- **⚡ Fast Analytics**: Powered by DuckDB and Pandas for efficient data processing
- **🔒 Safe Execution**: Governance layer with allowlist/denylist for secure operations
- **🧠 Local LLM Support**: Uses Ollama for free, local LLM inference (no API costs)
- **🔎 Vector Search**: ChromaDB integration for semantic search over dataset metadata
- **📝 Chat History**: Maintain conversation context per dataset

## 🛠️ Tech Stack

### Core Technologies
- **API Framework**: FastAPI
- **LLM**: Ollama (local, free)
- **Embeddings**: sentence-transformers
- **Vector DB**: ChromaDB (local)
- **Analytics Engine**: DuckDB + Pandas
- **Data Profiling**: ydata-profiling
- **Visualization**: Plotly, Matplotlib
- **Database**: SQLite (development)

### Development Tools
- **Linting**: Ruff
- **Testing**: Pytest
- **Python**: >=3.10

## 📋 Prerequisites

- Python 3.10 or higher
- [Ollama](https://ollama.ai/) installed and running locally
- A compatible LLM model downloaded in Ollama (e.g., `llama2`, `mistral`, `codellama`)

### Installing Ollama

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

After installation, pull a model:
```bash
ollama pull llama2
# or
ollama pull mistral
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd analytica-ai

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Create necessary directories
mkdir -p data/uploads data/processed data/samples
mkdir -p artifacts/profiles artifacts/charts artifacts/logs
mkdir -p storage/vectordb storage/sqlite
```

### 3. Seed Sample Data (Optional)

```bash
python scripts/seed_sample_data.py
```

### 4. Start the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Or with debug logging
LOG_LEVEL=DEBUG uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/healthz

## 📖 Usage

### Using the Web UI (Swagger)

1. Open http://localhost:8000/docs in your browser
2. Use the interactive API documentation to:
   - Upload datasets via `POST /datasets/upload`
   - List datasets via `GET /datasets`
   - Get dataset metadata via `GET /datasets/{dataset_id}`
   - Ask questions via `POST /chat/ask`
   - View chat history via `GET /chat/history/{dataset_id}`

### Using cURL

#### 1. Health Check
```bash
curl -sS http://localhost:8000/healthz
```

#### 2. Upload a Dataset
```bash
export BASE_URL="http://localhost:8000"

# Upload CSV
curl -sS -X POST "$BASE_URL/datasets/upload" \
  -F "file=@data/samples/sales_sample.csv"

# Upload Excel
curl -sS -X POST "$BASE_URL/datasets/upload" \
  -F "file=@data/samples/sales_sample.xlsx"
```

#### 3. Get Dataset ID
```bash
export DATASET_ID=$(curl -sS -X POST "$BASE_URL/datasets/upload" \
  -F "file=@data/samples/sales_sample.csv" | \
  python -c "import sys,json; print(json.load(sys.stdin)['dataset_id'])")

echo "$DATASET_ID"
```

#### 4. List All Datasets
```bash
curl -sS "$BASE_URL/datasets"
```

#### 5. Get Dataset Metadata
```bash
curl -sS "$BASE_URL/datasets/$DATASET_ID"
```

#### 6. Ask a Question
```bash
# With chart
curl -sS -X POST "$BASE_URL/chat/ask" \
  -H "Content-Type: application/json" \
  -d "{
    \"dataset_id\": \"$DATASET_ID\",
    \"question\": \"What columns are in this dataset?\",
    \"include_chart\": true
  }"

# Without chart
curl -sS -X POST "$BASE_URL/chat/ask" \
  -H "Content-Type: application/json" \
  -d "{
    \"dataset_id\": \"$DATASET_ID\",
    \"question\": \"Give me a summary of this dataset\",
    \"include_chart\": false
  }"
```

#### 7. View Chat History
```bash
curl -sS "$BASE_URL/chat/history/$DATASET_ID?limit=20"
```

#### 8. Get Available Chart Types
```bash
curl -sS "$BASE_URL/charts/$DATASET_ID/available"
```

### Pretty Print JSON Responses

If you have `jq`:
```bash
curl -sS "$BASE_URL/datasets/$DATASET_ID" | jq
```

Or using Python:
```bash
curl -sS "$BASE_URL/datasets/$DATASET_ID" | python -m json.tool
```

## 🏗️ Project Structure

```
analytica-ai/
├── app/
│   ├── api/              # FastAPI routes and dependencies
│   │   └── routes/       # API endpoints (datasets, chat, charts, health)
│   ├── core/             # Configuration, logging, errors, constants
│   ├── db/               # Database models and session management
│   ├── domain/           # Domain models and API schemas
│   ├── services/         # Business logic services
│   │   ├── analytics/    # DuckDB/Pandas analytics engine
│   │   ├── charts/       # Chart generation (Plotly/Matplotlib)
│   │   ├── governance/   # Security policies and PII redaction
│   │   ├── ingest/       # File loading and dataset registration
│   │   ├── llm/          # LLM agent and providers (Ollama, etc.)
│   │   ├── metadata_layer/ # Metadata storage and glossary
│   │   ├── profiling/    # Dataset profiling and semantic inference
│   │   └── retrieval/    # Vector search and embeddings
│   ├── utils/            # Utility functions
│   └── main.py           # FastAPI application entry point
├── artifacts/            # Generated profiles, charts, logs
├── configs/              # YAML configuration files
├── data/                 # Uploaded datasets and samples
├── scripts/              # Utility scripts
├── storage/              # SQLite DB and ChromaDB storage
├── tests/                # Test suite
├── ui/                   # Frontend (Next.js)
├── requirements.txt      # Python dependencies
├── pyproject.toml        # Project metadata and tooling config
└── README.md
```

## 🔧 Configuration

Configuration is managed through:
- **Environment variables** (`.env` file)
- **YAML configs** in `configs/` directory:
  - `app.yaml` - Application settings
  - `llm.yaml` - LLM provider configuration
  - `embedding.yaml` - Embedding model settings
  - `logging.yaml` - Logging configuration
  - `safety.yaml` - Governance and security policies

### Key Environment Variables

Create a `.env` file with:
```env
# Application
APP_NAME=analytica-ai
ENV=dev
LOG_LEVEL=INFO

# Data
DATA_DIR=./data
MAX_UPLOAD_MB=100

# LLM
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Vector DB
CHROMA_PERSIST_DIR=./storage/vectordb/chroma
```

## 🧪 Development

### Running Tests

```bash
pytest
```

### Linting

```bash
ruff check .
```

### Code Formatting

```bash
ruff format .
```

## 🔒 Security & Governance

The platform includes a governance layer that:
- **Allows** safe operations: describe, aggregations, correlations, filtering, sorting
- **Denies** unsafe operations: arbitrary Python execution, file system access, network calls
- **PII Detection**: Optional redaction of sensitive fields (email, phone, SSN, etc.)
- **Output Requirements**: Assumptions, methods, and limits are always included in responses

See `configs/safety.yaml` for detailed policy configuration.

## 📝 API Endpoints

### Datasets
- `POST /datasets/upload` - Upload and profile a dataset
- `GET /datasets` - List all datasets
- `GET /datasets/{dataset_id}` - Get dataset metadata

### Chat
- `POST /chat/ask` - Ask a question about a dataset
- `GET /chat/history/{dataset_id}` - Get chat history for a dataset

### Charts
- `GET /charts/{dataset_id}/available` - List available chart types

### Health
- `GET /healthz` - Health check endpoint

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

[Add your license here]

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- LLM support via [Ollama](https://ollama.ai/)
- Vector search powered by [ChromaDB](https://www.trychroma.com/)
- Analytics engine uses [DuckDB](https://duckdb.org/)

---

**Note**: This project is configured to use free, local LLMs by default. No API keys or external services required for basic functionality.
