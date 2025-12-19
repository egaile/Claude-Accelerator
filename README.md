# Claude Partner Accelerator

An open-source AI toolkit for building Claude-powered applications with intelligent model routing, pre-built prompt templates, and cost visibility.

## Features

- **Intelligent Model Routing** - Automatically selects the optimal Claude model (Haiku, Sonnet, Opus) based on task complexity
- **Pre-built Prompt Templates** - Production-ready templates for RAG, extraction, classification, and more
- **Cost & Performance Visibility** - Track usage, estimate costs, and optimize spend
- **Evaluation Harness** - Compare outputs across models and prompt variations

## Quick Start

### Prerequisites

- Python 3.10+
- Anthropic API key

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/claude-partner-accelerator.git
cd claude-partner-accelerator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment template
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Run the API Server

```bash
# Start the API server
uvicorn src.main:app --reload --port 8000

# API is now available at http://localhost:8000
# Interactive docs at http://localhost:8000/docs
```

### Docker Setup

```bash
# Start all services
docker-compose up

# API: http://localhost:8000
# Dashboard: http://localhost:8501 (when implemented)
```

## API Usage

### Get Model Routing Recommendation

```bash
curl -X POST http://localhost:8000/v1/route \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Classify this email as spam or not spam: You won a prize!",
    "max_tokens": 100
  }'
```

Response:
```json
{
  "recommended_model": "claude-3-haiku-20240307",
  "complexity_score": 0.25,
  "detected_task_type": "classification",
  "reasoning": "Low complexity (0.25) classification task - Haiku sufficient",
  "estimated_cost": {
    "total_cost": 0.0001
  }
}
```

### Execute Completion with Auto-Routing

```bash
curl -X POST http://localhost:8000/v1/complete \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain the theory of relativity in simple terms",
    "max_tokens": 500
  }'
```

### List Available Templates

```bash
curl http://localhost:8000/v1/templates
```

### Execute a Template

```bash
curl -X POST http://localhost:8000/v1/templates/classification_v1/execute \
  -H "Content-Type: application/json" \
  -d '{
    "parameters": {
      "content": "I love this product!",
      "categories": [
        {"name": "positive", "description": "Positive sentiment"},
        {"name": "negative", "description": "Negative sentiment"}
      ]
    }
  }'
```

## Model Routing

The router selects models based on task complexity (0.0 - 1.0):

| Complexity Score | Model | Use Case |
|-----------------|-------|----------|
| < 0.3 | Claude 3 Haiku | Simple classification, extraction |
| 0.3 - 0.7 | Claude Sonnet 4 | Most tasks, balanced performance |
| > 0.7 | Claude Opus 4 | Complex reasoning, analysis |

Complexity is calculated from:
- Input/output length
- Task type
- Instruction complexity
- Domain specificity
- Reasoning depth

## Available Templates

| Template | Description | Recommended Model |
|----------|-------------|-------------------|
| `rag_qa_v1` | RAG-based Q&A with citations | Sonnet |
| `extraction_v1` | Structured data extraction | Haiku |
| `classification_v1` | Multi-label classification | Haiku |

## Project Structure

```
src/
├── api/
│   ├── routes/         # API endpoints
│   └── schemas/        # Request/response models
├── core/
│   ├── router/         # Model routing logic
│   ├── templates/      # Template engine
│   └── clients/        # API clients
└── main.py             # FastAPI application

templates/              # YAML template definitions
tests/                  # Test suite
```

## Development

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Anthropic API key | Yes |
| `DATABASE_URL` | Database connection string | No (defaults to SQLite) |
| `APP_ENV` | Environment (development/staging/production) | No |
| `LOG_LEVEL` | Logging level | No |

See `.env.example` for all available options.

## License

MIT
