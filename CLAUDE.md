# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Claude Partner Accelerator (CPA) is an open-source AI toolkit that provides:
- Intelligent model routing (auto-selects optimal Claude model based on task complexity)
- Pre-built prompt templates for common enterprise use cases
- Cost and performance visibility dashboard
- Evaluation harness for comparing outputs across models/prompts

**Current State**: This repository contains the PRD specification (`docs/Claude Paratner Accelerator (1).md`). The implementation has not yet been built.

## Architecture

```
CLIENT LAYER (Streamlit UI, CLI, Python SDK)
        ↓
API LAYER (FastAPI endpoints)
        ↓
CORE SERVICES
├── Model Router: Task classifier → Complexity scorer → Model selector
├── Template Engine: YAML templates + Jinja2 rendering
└── Evaluation Engine: LLM-as-judge for output comparison
        ↓
INFRASTRUCTURE (Anthropic API / Bedrock / Vertex AI, PostgreSQL, Redis)
```

### Key Subsystems

**Model Router** - Routes requests based on complexity score (0.0-1.0):
- < 0.3 → Claude 3 Haiku
- 0.3-0.7 → Claude Sonnet 4
- > 0.7 → Claude Sonnet 4

Complexity is calculated from: input/output length, task type, instruction complexity, domain specificity, reasoning depth.

**Template Engine** - 6 core templates defined in YAML:
1. RAG Q&A - Document retrieval with citations
2. Extraction - Structured data extraction to JSON schema
3. Classification - Multi-label categorization
4. Code Review - Analysis with severity levels
5. Summarization - Adaptive length (tweet/paragraph/page/executive)
6. Conversation - Stateful chat with history

**Task Types**: classification, extraction, summarization, generation, code, reasoning, conversation, translation

## Planned Project Structure

```
src/
├── api/
│   ├── routes/       # routing.py, completion.py, templates.py, evaluation.py, usage.py
│   └── middleware/   # logging.py, rate_limiting.py
├── core/
│   ├── router/       # classifier.py, scorer.py, selector.py, pricing.py
│   ├── templates/    # engine.py, registry.py, validator.py
│   ├── evaluation/   # judge.py, comparator.py, metrics.py
│   └── clients/      # anthropic.py, bedrock.py, vertex.py
├── db/               # models.py, repository.py, migrations/
└── dashboard/        # Streamlit app
templates/            # YAML template files
terraform/            # AWS and GCP infrastructure
```

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/v1/route` | POST | Get model routing recommendation |
| `/v1/complete` | POST | Execute completion with auto-routing |
| `/v1/templates` | GET | List templates |
| `/v1/templates/{id}` | GET | Get template details |
| `/v1/templates/{id}/execute` | POST | Execute template |
| `/v1/evaluate/compare` | POST | Compare models/prompts |
| `/v1/usage/summary` | GET | Usage summary |
| `/v1/usage/costs` | GET | Cost breakdown |
| `/v1/health` | GET | Health check |

## Development Commands (When Implemented)

```bash
# Install dependencies
pip install -e ".[dev]"

# Run API server
uvicorn src.main:app --reload --port 8000

# Run dashboard
streamlit run src/dashboard/app.py --server.port 8501

# Run tests
pytest tests/

# Run with Docker
docker-compose up
```

## Environment Variables

Required:
- `ANTHROPIC_API_KEY` - At least one provider required
- `DATABASE_URL` - PostgreSQL or SQLite connection string

Optional:
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` - For Bedrock
- `GOOGLE_APPLICATION_CREDENTIALS` - For Vertex AI
- `REDIS_URL` - For caching
- `APP_ENV`, `LOG_LEVEL`, `API_PORT`, `DASHBOARD_PORT`
- `ENABLE_CACHING`, `ENABLE_USAGE_TRACKING` - Feature flags

## Model Pricing Reference

```
Claude 3 Haiku:    $0.00025/1K input, $0.00125/1K output, ~300ms latency
Claude Sonnet 4:   $0.003/1K input,   $0.015/1K output,   ~800ms latency
```

## Implementation Phases

**Phase 1 (MVP)**: Basic model router, 3 templates, /route + /complete + /templates endpoints, Streamlit dashboard, Docker Compose

**Phase 2**: Full evaluation engine, cost dashboard, 6-template library, Bedrock + Vertex AI clients

**Phase 3**: Terraform infrastructure, authentication, rate limiting, audit logging
