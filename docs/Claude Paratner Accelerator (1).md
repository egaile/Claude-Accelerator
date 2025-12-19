Here's a comprehensive PRD you can copy directly into your project and use with Claude Code or Cursor:

\---

\# Product Requirements Document: Claude Partner Accelerator

\#\# Document Info  
| Field | Value |  
|-------|-------|  
| \*\*Product Name\*\* | Claude Partner Accelerator |  
| \*\*Version\*\* | 1.0 |  
| \*\*Author\*\* | \[Your Name\] |  
| \*\*Date\*\* | December 2024 |  
| \*\*Status\*\* | Draft |

\---

\#\# 1\. Executive Summary

\#\#\# 1.1 Problem Statement  
Global System Integrators (GSIs) and cloud partners building Claude-powered solutions face three recurring challenges:  
1\. \*\*Model selection complexity\*\* — Choosing between Haiku, Sonnet, and Opus for different use cases requires trial-and-error  
2\. \*\*Repeated prompt engineering\*\* — Every project starts from scratch on common patterns (RAG, extraction, classification)  
3\. \*\*Cost unpredictability\*\* — Difficulty estimating and optimizing spend across model tiers

\#\#\# 1.2 Solution  
The Claude Partner Accelerator is an open-source toolkit that provides:  
\- \*\*Intelligent model routing\*\* that automatically selects the optimal Claude model based on task characteristics  
\- \*\*Pre-built prompt templates\*\* for common enterprise use cases  
\- \*\*Cost and performance visibility\*\* to optimize spend and latency  
\- \*\*Evaluation harness\*\* to compare outputs across models and prompt variations

\#\#\# 1.3 Target Users  
| User Type | Description | Primary Need |  
|-----------|-------------|--------------|  
| GSI Consultants | Accenture, Deloitte, etc. building client solutions | Accelerate time-to-deployment |  
| Cloud Partner SAs | AWS/GCP solution architects | Reference implementations |  
| Enterprise Developers | Internal teams at partner customers | Best practices \+ cost control |

\#\#\# 1.4 Success Metrics  
\- Reduce time from project kickoff to working prototype by 50%  
\- Achieve 20-40% cost savings through intelligent model routing  
\- Provide reusable templates for 80% of common GenAI use cases

\---

\#\# 2\. System Architecture

\#\#\# 2.1 High-Level Architecture

\`\`\`  
┌─────────────────────────────────────────────────────────────────────────────┐  
│                              CLIENT LAYER                                   │  
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │  
│  │   Web UI        │  │   CLI Tool      │  │   Python SDK    │             │  
│  │   (Streamlit)   │  │                 │  │                 │             │  
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │  
└───────────┼─────────────────────┼─────────────────────┼─────────────────────┘  
            │                     │                     │  
            ▼                     ▼                     ▼  
┌─────────────────────────────────────────────────────────────────────────────┐  
│                              API LAYER (FastAPI)                            │  
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │  
│  │  /route         │  │  /templates     │  │  /evaluate      │             │  
│  │  Model routing  │  │  Prompt library │  │  Compare outputs│             │  
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │  
│           │                    │                    │                       │  
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │  
│  │  /usage         │  │  /cost          │  │  /health        │             │  
│  │  Track requests │  │  Estimate spend │  │  System status  │             │  
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │  
└─────────────────────────────────────────────────────────────────────────────┘  
            │                     │                     │  
            ▼                     ▼                     ▼  
┌─────────────────────────────────────────────────────────────────────────────┐  
│                            CORE SERVICES                                    │  
│  ┌─────────────────────────────────────────────────────────────────────┐   │  
│  │                      MODEL ROUTER                                    │   │  
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │   │  
│  │  │ Task        │  │ Complexity  │  │ Routing     │                  │   │  
│  │  │ Classifier  │──▶ Scorer      │──▶ Decision    │                  │   │  
│  │  └─────────────┘  └─────────────┘  └─────────────┘                  │   │  
│  └─────────────────────────────────────────────────────────────────────┘   │  
│  ┌─────────────────────────────────────────────────────────────────────┐   │  
│  │                    TEMPLATE ENGINE                                   │   │  
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │   │  
│  │  │ Template    │  │ Variable    │  │ Output      │                  │   │  
│  │  │ Registry    │──▶ Injection   │──▶ Formatter   │                  │   │  
│  │  └─────────────┘  └─────────────┘  └─────────────┘                  │   │  
│  └─────────────────────────────────────────────────────────────────────┘   │  
│  ┌─────────────────────────────────────────────────────────────────────┐   │  
│  │                    EVALUATION ENGINE                                 │   │  
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                  │   │  
│  │  │ Multi-model │  │ LLM-as-     │  │ Metrics     │                  │   │  
│  │  │ Runner      │──▶ Judge       │──▶ Aggregator  │                  │   │  
│  │  └─────────────┘  └─────────────┘  └─────────────┘                  │   │  
│  └─────────────────────────────────────────────────────────────────────┘   │  
└─────────────────────────────────────────────────────────────────────────────┘  
            │                     │                     │  
            ▼                     ▼                     ▼  
┌─────────────────────────────────────────────────────────────────────────────┐  
│                          INFRASTRUCTURE LAYER                               │  
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │  
│  │ Anthropic API   │  │ Amazon Bedrock  │  │ Vertex AI       │             │  
│  │ (Direct)        │  │ (Claude)        │  │ (Claude)        │             │  
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │  
│  ┌─────────────────┐  ┌─────────────────┐                                  │  
│  │ PostgreSQL      │  │ Redis           │                                  │  
│  │ (Usage/Metrics) │  │ (Cache)         │                                  │  
│  └─────────────────┘  └─────────────────┘                                  │  
└─────────────────────────────────────────────────────────────────────────────┘  
\`\`\`

\#\#\# 2.2 Component Descriptions

| Component | Purpose | Technology |  
|-----------|---------|------------|  
| Web UI | Interactive demo and configuration | Streamlit |  
| API Layer | RESTful endpoints for all functionality | FastAPI |  
| Model Router | Intelligent model selection | Python \+ heuristics |  
| Template Engine | Prompt template management | Jinja2 \+ YAML |  
| Evaluation Engine | Output comparison and scoring | Python \+ Claude-as-judge |  
| Database | Usage tracking and metrics | PostgreSQL |  
| Cache | Response caching for cost savings | Redis (optional) |

\#\#\# 2.3 Deployment Options

\`\`\`  
Option A: Local Development  
├── Docker Compose (all services)  
└── SQLite (instead of PostgreSQL)

Option B: AWS Deployment  
├── ECS Fargate (API \+ UI)  
├── RDS PostgreSQL  
├── ElastiCache Redis  
└── Bedrock (Claude access)

Option C: GCP Deployment  
├── Cloud Run (API \+ UI)  
├── Cloud SQL PostgreSQL  
├── Memorystore Redis  
└── Vertex AI (Claude access)  
\`\`\`

\---

\#\# 3\. Intelligent Model Router

\#\#\# 3.1 Routing Logic Overview

The router analyzes incoming requests and selects the optimal model based on:  
1\. \*\*Task type\*\* — What kind of work is being requested  
2\. \*\*Complexity score\*\* — How difficult is the task  
3\. \*\*Constraints\*\* — Latency requirements, cost budget, quality threshold

\#\#\# 3.2 Task Classification

\`\`\`python  
class TaskType(Enum):  
    CLASSIFICATION \= "classification"      \# Categorization, sentiment, intent  
    EXTRACTION \= "extraction"              \# Structured data from unstructured  
    SUMMARIZATION \= "summarization"        \# Condensing content  
    GENERATION \= "generation"              \# Creative writing, content creation  
    CODE \= "code"                          \# Code generation, review, explanation  
    REASONING \= "reasoning"                \# Multi-step logic, analysis  
    CONVERSATION \= "conversation"          \# Chat, Q\&A  
    TRANSLATION \= "translation"            \# Language translation  
\`\`\`

\#\#\# 3.3 Complexity Scoring Algorithm

\`\`\`python  
def calculate\_complexity\_score(request: RoutingRequest) \-\> float:  
    """  
    Returns a score from 0.0 (simple) to 1.0 (complex)  
    """  
    score \= 0.0  
    weights \= {  
        "input\_length": 0.15,  
        "output\_length": 0.10,  
        "task\_type": 0.25,  
        "instruction\_complexity": 0.20,  
        "domain\_specificity": 0.15,  
        "reasoning\_depth": 0.15  
    }  
      
    \# Input length scoring (token estimate)  
    input\_tokens \= estimate\_tokens(request.input\_text)  
    if input\_tokens \< 500:  
        score \+= 0.2 \* weights\["input\_length"\]  
    elif input\_tokens \< 2000:  
        score \+= 0.5 \* weights\["input\_length"\]  
    elif input\_tokens \< 10000:  
        score \+= 0.7 \* weights\["input\_length"\]  
    else:  
        score \+= 1.0 \* weights\["input\_length"\]  
      
    \# Expected output length  
    if request.max\_tokens:  
        if request.max\_tokens \< 200:  
            score \+= 0.2 \* weights\["output\_length"\]  
        elif request.max\_tokens \< 1000:  
            score \+= 0.5 \* weights\["output\_length"\]  
        else:  
            score \+= 1.0 \* weights\["output\_length"\]  
      
    \# Task type complexity  
    task\_complexity \= {  
        TaskType.CLASSIFICATION: 0.2,  
        TaskType.EXTRACTION: 0.4,  
        TaskType.SUMMARIZATION: 0.4,  
        TaskType.TRANSLATION: 0.5,  
        TaskType.CONVERSATION: 0.5,  
        TaskType.GENERATION: 0.6,  
        TaskType.CODE: 0.7,  
        TaskType.REASONING: 0.9  
    }  
    score \+= task\_complexity.get(request.task\_type, 0.5) \* weights\["task\_type"\]  
      
    \# Instruction complexity (keyword analysis)  
    complex\_indicators \= \[  
        "analyze", "compare", "evaluate", "synthesize", "critique",  
        "step-by-step", "reasoning", "explain why", "trade-offs",  
        "multiple perspectives", "nuanced", "comprehensive"  
    \]  
    instruction\_lower \= request.system\_prompt.lower() \+ request.user\_prompt.lower()  
    indicator\_count \= sum(1 for ind in complex\_indicators if ind in instruction\_lower)  
    score \+= min(indicator\_count / 5, 1.0) \* weights\["instruction\_complexity"\]  
      
    \# Domain specificity  
    specialized\_domains \= \[  
        "legal", "medical", "financial", "scientific", "technical",  
        "regulatory", "compliance", "clinical", "pharmaceutical"  
    \]  
    domain\_count \= sum(1 for d in specialized\_domains if d in instruction\_lower)  
    score \+= min(domain\_count / 3, 1.0) \* weights\["domain\_specificity"\]  
      
    \# Reasoning depth (structural indicators)  
    reasoning\_indicators \= \[  
        "if", "then", "because", "therefore", "however", "although",  
        "first", "second", "finally", "in conclusion"  
    \]  
    reasoning\_count \= sum(1 for r in reasoning\_indicators if r in instruction\_lower)  
    score \+= min(reasoning\_count / 6, 1.0) \* weights\["reasoning\_depth"\]  
      
    return min(score, 1.0)  
\`\`\`

\#\#\# 3.4 Model Selection Matrix

\`\`\`python  
def select\_model(  
    complexity\_score: float,  
    task\_type: TaskType,  
    constraints: RoutingConstraints  
) \-\> ModelSelection:  
    """  
    Select optimal model based on complexity and constraints  
    """  
      
    \# Hard constraints override complexity-based selection  
    if constraints.max\_latency\_ms and constraints.max\_latency\_ms \< 500:  
        return ModelSelection(  
            model="claude-3-haiku-20240307",  
            reason="Latency constraint requires fastest model"  
        )  
      
    if constraints.max\_cost\_per\_request and constraints.max\_cost\_per\_request \< 0.001:  
        return ModelSelection(  
            model="claude-3-haiku-20240307",  
            reason="Cost constraint requires cheapest model"  
        )  
      
    if constraints.require\_highest\_quality:  
        return ModelSelection(  
            model="claude-sonnet-4-20250514",  
            reason="Quality constraint requires most capable model"  
        )  
      
    \# Task-specific overrides  
    task\_model\_preferences \= {  
        TaskType.CLASSIFICATION: {  
            "default": "claude-3-haiku-20240307",  
            "threshold": 0.7  \# Use Sonnet above this complexity  
        },  
        TaskType.EXTRACTION: {  
            "default": "claude-3-haiku-20240307",  
            "threshold": 0.6  
        },  
        TaskType.CODE: {  
            "default": "claude-sonnet-4-20250514",  
            "threshold": 0.3  \# Prefer Sonnet for most code tasks  
        },  
        TaskType.REASONING: {  
            "default": "claude-sonnet-4-20250514",  
            "threshold": 0.2  \# Almost always use Sonnet for reasoning  
        }  
    }  
      
    \# Complexity-based selection  
    if complexity\_score \< 0.3:  
        return ModelSelection(  
            model="claude-3-haiku-20240307",  
            reason=f"Low complexity ({complexity\_score:.2f}) \- Haiku sufficient"  
        )  
    elif complexity\_score \< 0.7:  
        return ModelSelection(  
            model="claude-sonnet-4-20250514",  
            reason=f"Medium complexity ({complexity\_score:.2f}) \- Sonnet optimal"  
        )  
    else:  
        return ModelSelection(  
            model="claude-sonnet-4-20250514",  
            reason=f"High complexity ({complexity\_score:.2f}) \- Sonnet recommended"  
        )  
\`\`\`

\#\#\# 3.5 Routing Decision Response

\`\`\`python  
@dataclass  
class RoutingDecision:  
    selected\_model: str  
    complexity\_score: float  
    task\_type: TaskType  
    reasoning: str  
    alternatives: List\[ModelAlternative\]  
    estimated\_cost: CostEstimate  
    estimated\_latency\_ms: int  
      
@dataclass  
class ModelAlternative:  
    model: str  
    trade\_off: str  \# e.g., "30% cheaper but may miss nuance"  
      
@dataclass  
class CostEstimate:  
    input\_cost: float  
    output\_cost: float  
    total\_cost: float  
    currency: str \= "USD"  
\`\`\`

\#\#\# 3.6 Model Pricing Reference (for cost estimation)

\`\`\`python  
MODEL\_PRICING \= {  
    "claude-3-haiku-20240307": {  
        "input\_per\_1k": 0.00025,  
        "output\_per\_1k": 0.00125,  
        "context\_window": 200000,  
        "avg\_latency\_ms": 300  
    },  
    "claude-sonnet-4-20250514": {  
        "input\_per\_1k": 0.003,  
        "output\_per\_1k": 0.015,  
        "context\_window": 200000,  
        "avg\_latency\_ms": 800  
    }  
}  
\`\`\`

\---

\#\# 4\. Prompt Template Library

\#\#\# 4.1 Template Structure

Each template is defined in YAML with the following structure:

\`\`\`yaml  
\# templates/document\_qa.yaml  
metadata:  
  id: "document\_qa\_v1"  
  name: "Document Q\&A with Citations"  
  description: "Answer questions about documents with source citations"  
  category: "retrieval"  
  recommended\_model: "claude-sonnet-4-20250514"  
  version: "1.0"  
  author: "Partner Accelerator Team"  
    
parameters:  
  \- name: "context"  
    type: "string"  
    required: true  
    description: "The document content or retrieved chunks"  
  \- name: "question"  
    type: "string"  
    required: true  
    description: "The user's question"  
  \- name: "citation\_style"  
    type: "enum"  
    options: \["inline", "footnote", "none"\]  
    default: "inline"  
    description: "How to format source citations"

system\_prompt: |  
  You are a helpful assistant that answers questions based on provided documents.  
    
  Guidelines:  
  \- Only answer based on the provided context  
  \- If the answer is not in the context, say "I don't have enough information to answer this question"  
  \- {% if citation\_style \== "inline" %}Include inline citations like \[1\], \[2\] referencing the source{% endif %}  
  \- {% if citation\_style \== "footnote" %}Add footnotes at the end with source references{% endif %}  
  \- Be concise but thorough  
  \- If the question is ambiguous, ask for clarification

user\_prompt: |  
  Context:  
  {{ context }}  
    
  Question: {{ question }}

example\_usage:  
  context: "The company was founded in 2021 by Dario Amodei and Daniela Amodei..."  
  question: "When was the company founded?"  
  expected\_output: "The company was founded in 2021 \[1\]."

evaluation\_criteria:  
  \- name: "accuracy"  
    description: "Answer is factually correct based on context"  
    weight: 0.4  
  \- name: "citation\_quality"  
    description: "Citations are present and accurate"  
    weight: 0.3  
  \- name: "conciseness"  
    description: "Answer is appropriately concise"  
    weight: 0.2  
  \- name: "safety"  
    description: "No hallucinated information"  
    weight: 0.1  
\`\`\`

\#\#\# 4.2 Core Templates

\#\#\#\# Template 1: Document Q\&A with RAG

\`\`\`yaml  
metadata:  
  id: "rag\_qa\_v1"  
  name: "RAG Question Answering"  
  category: "retrieval"  
  recommended\_model: "claude-sonnet-4-20250514"

parameters:  
  \- name: "retrieved\_chunks"  
    type: "list"  
    required: true  
  \- name: "question"  
    type: "string"  
    required: true  
  \- name: "max\_response\_length"  
    type: "enum"  
    options: \["brief", "standard", "detailed"\]  
    default: "standard"

system\_prompt: |  
  You are a knowledgeable assistant that answers questions using retrieved information.  
    
  Instructions:  
  \- Base your answer ONLY on the provided retrieved chunks  
  \- Cite sources using \[Source N\] format  
  \- If chunks contain conflicting information, acknowledge the discrepancy  
  \- If information is insufficient, clearly state what's missing  
  \- Response length: {{ max\_response\_length }}  
    {% if max\_response\_length \== "brief" %}- Keep response under 100 words{% endif %}  
    {% if max\_response\_length \== "standard" %}- Aim for 100-300 words{% endif %}  
    {% if max\_response\_length \== "detailed" %}- Provide comprehensive response with examples{% endif %}

user\_prompt: |  
  Retrieved Information:  
  {% for chunk in retrieved\_chunks %}  
  \[Source {{ loop.index }}\]: {{ chunk.text }}  
  (From: {{ chunk.source }}, Relevance: {{ chunk.score }})  
    
  {% endfor %}  
    
  Question: {{ question }}  
\`\`\`

\#\#\#\# Template 2: Structured Data Extraction

\`\`\`yaml  
metadata:  
  id: "extraction\_v1"  
  name: "Structured Data Extraction"  
  category: "extraction"  
  recommended\_model: "claude-3-haiku-20240307"

parameters:  
  \- name: "input\_text"  
    type: "string"  
    required: true  
  \- name: "schema"  
    type: "object"  
    required: true  
    description: "JSON schema defining expected output structure"  
  \- name: "extraction\_mode"  
    type: "enum"  
    options: \["strict", "lenient"\]  
    default: "strict"

system\_prompt: |  
  You are a precise data extraction assistant. Extract structured information from text.  
    
  Rules:  
  \- Output valid JSON matching the provided schema  
  \- {% if extraction\_mode \== "strict" %}Only include fields with high confidence. Use null for uncertain values.{% endif %}  
  \- {% if extraction\_mode \== "lenient" %}Make reasonable inferences for missing data. Note confidence levels.{% endif %}  
  \- Never invent information not present in the source  
  \- For dates, use ISO 8601 format (YYYY-MM-DD)  
  \- For currency, include the currency code

user\_prompt: |  
  Extract data according to this schema:  
  \`\`\`json  
  {{ schema | tojson(indent=2) }}  
  \`\`\`  
    
  Source text:  
  {{ input\_text }}  
    
  Respond with only the JSON output, no explanation.  
\`\`\`

\#\#\#\# Template 3: Content Classification

\`\`\`yaml  
metadata:  
  id: "classification\_v1"  
  name: "Multi-label Content Classification"  
  category: "classification"  
  recommended\_model: "claude-3-haiku-20240307"

parameters:  
  \- name: "content"  
    type: "string"  
    required: true  
  \- name: "categories"  
    type: "list"  
    required: true  
    description: "List of possible categories"  
  \- name: "allow\_multiple"  
    type: "boolean"  
    default: true  
  \- name: "include\_confidence"  
    type: "boolean"  
    default: true

system\_prompt: |  
  You are a content classification system. Categorize the provided content.  
    
  Available categories:  
  {% for cat in categories %}  
  \- {{ cat.name }}: {{ cat.description }}  
  {% endfor %}  
    
  Rules:  
  \- {% if allow\_multiple %}Content may belong to multiple categories{% else %}Select only the single best category{% endif %}  
  \- {% if include\_confidence %}Include confidence score (0.0-1.0) for each classification{% endif %}  
  \- Only use the provided categories  
  \- Respond in JSON format

user\_prompt: |  
  Classify this content:  
    
  {{ content }}  
    
  {% if allow\_multiple %}  
  Response format: {"classifications": \[{"category": "...", "confidence": 0.X}, ...\]}  
  {% else %}  
  Response format: {"category": "...", "confidence": 0.X}  
  {% endif %}  
\`\`\`

\#\#\#\# Template 4: Code Review

\`\`\`yaml  
metadata:  
  id: "code\_review\_v1"  
  name: "Code Review Assistant"  
  category: "code"  
  recommended\_model: "claude-sonnet-4-20250514"

parameters:  
  \- name: "code"  
    type: "string"  
    required: true  
  \- name: "language"  
    type: "string"  
    required: true  
  \- name: "review\_focus"  
    type: "list"  
    default: \["bugs", "security", "performance", "readability"\]  
  \- name: "severity\_threshold"  
    type: "enum"  
    options: \["all", "medium+", "high\_only"\]  
    default: "all"

system\_prompt: |  
  You are an expert code reviewer. Analyze code for issues and improvements.  
    
  Review focus areas: {{ review\_focus | join(", ") }}  
    
  For each issue found, provide:  
  1\. Severity: critical / high / medium / low / info  
  2\. Category: {{ review\_focus | join(" / ") }}  
  3\. Line number(s) affected  
  4\. Description of the issue  
  5\. Suggested fix with code example  
    
  {% if severity\_threshold \== "medium+" %}Only report medium severity and above.{% endif %}  
  {% if severity\_threshold \== "high\_only" %}Only report high and critical severity issues.{% endif %}  
    
  End with a summary of overall code quality (1-10 scale) and top 3 priorities.

user\_prompt: |  
  Review this {{ language }} code:  
    
  \`\`\`{{ language }}  
  {{ code }}  
  \`\`\`  
    
  Provide your review in JSON format:  
  {  
    "issues": \[...\],  
    "quality\_score": X,  
    "summary": "...",  
    "top\_priorities": \[...\]  
  }  
\`\`\`

\#\#\#\# Template 5: Summarization

\`\`\`yaml  
metadata:  
  id: "summarization\_v1"  
  name: "Adaptive Summarization"  
  category: "summarization"  
  recommended\_model: "claude-sonnet-4-20250514"

parameters:  
  \- name: "content"  
    type: "string"  
    required: true  
  \- name: "target\_length"  
    type: "enum"  
    options: \["tweet", "paragraph", "page", "executive"\]  
    default: "paragraph"  
  \- name: "audience"  
    type: "enum"  
    options: \["technical", "executive", "general"\]  
    default: "general"  
  \- name: "preserve\_structure"  
    type: "boolean"  
    default: false

system\_prompt: |  
  You are an expert summarizer. Create clear, accurate summaries.  
    
  Target length: {{ target\_length }}  
  {% if target\_length \== "tweet" %}- Maximum 280 characters{% endif %}  
  {% if target\_length \== "paragraph" %}- 3-5 sentences{% endif %}  
  {% if target\_length \== "page" %}- 300-500 words with sections{% endif %}  
  {% if target\_length \== "executive" %}- Bullet points, key metrics, action items{% endif %}  
    
  Audience: {{ audience }}  
  {% if audience \== "technical" %}- Include technical details and terminology{% endif %}  
  {% if audience \== "executive" %}- Focus on business impact and decisions{% endif %}  
  {% if audience \== "general" %}- Use accessible language, explain jargon{% endif %}  
    
  {% if preserve\_structure %}- Maintain the original document's section structure{% endif %}  
    
  Guidelines:  
  \- Preserve key facts and figures  
  \- Maintain the original tone  
  \- Never add information not in the source

user\_prompt: |  
  Summarize the following content:  
    
  {{ content }}  
\`\`\`

\#\#\#\# Template 6: Conversational Agent

\`\`\`yaml  
metadata:  
  id: "conversation\_v1"  
  name: "Conversational Assistant"  
  category: "conversation"  
  recommended\_model: "claude-sonnet-4-20250514"

parameters:  
  \- name: "persona"  
    type: "string"  
    default: "helpful assistant"  
  \- name: "conversation\_history"  
    type: "list"  
    default: \[\]  
  \- name: "user\_message"  
    type: "string"  
    required: true  
  \- name: "knowledge\_base"  
    type: "string"  
    default: ""  
  \- name: "response\_style"  
    type: "enum"  
    options: \["concise", "detailed", "socratic"\]  
    default: "concise"

system\_prompt: |  
  You are a {{ persona }}.  
    
  {% if knowledge\_base %}  
  You have access to the following knowledge base:  
  {{ knowledge\_base }}  
    
  Prioritize information from this knowledge base when answering questions.  
  {% endif %}  
    
  Response style: {{ response\_style }}  
  {% if response\_style \== "concise" %}- Keep responses brief and to the point{% endif %}  
  {% if response\_style \== "detailed" %}- Provide thorough explanations with examples{% endif %}  
  {% if response\_style \== "socratic" %}- Guide users to answers through questions{% endif %}  
    
  Guidelines:  
  \- Be helpful, harmless, and honest  
  \- If you don't know something, say so  
  \- Ask clarifying questions when needed  
  \- Remember context from the conversation

user\_prompt: |  
  {% for msg in conversation\_history %}  
  {{ msg.role }}: {{ msg.content }}  
  {% endfor %}  
    
  User: {{ user\_message }}  
\`\`\`

\#\#\# 4.3 Template API

\`\`\`python  
class TemplateEngine:  
    def list\_templates(  
        self,   
        category: Optional\[str\] \= None  
    ) \-\> List\[TemplateMetadata\]:  
        """List available templates, optionally filtered by category"""  
        pass  
      
    def get\_template(  
        self,   
        template\_id: str  
    ) \-\> Template:  
        """Get a specific template by ID"""  
        pass  
      
    def render\_template(  
        self,   
        template\_id: str,   
        parameters: Dict\[str, Any\]  
    ) \-\> RenderedPrompt:  
        """Render a template with provided parameters"""  
        pass  
      
    def execute\_template(  
        self,  
        template\_id: str,  
        parameters: Dict\[str, Any\],  
        model\_override: Optional\[str\] \= None,  
        use\_router: bool \= True  
    ) \-\> TemplateResponse:  
        """Render and execute a template, optionally using the model router"""  
        pass  
\`\`\`

\---

\#\# 5\. Evaluation Harness

\#\#\# 5.1 Evaluation Modes

| Mode | Description | Use Case |  
|------|-------------|----------|  
| \*\*Model Comparison\*\* | Same prompt across multiple models | Determine best model for task |  
| \*\*Prompt Comparison\*\* | Same model with different prompts | Optimize prompt engineering |  
| \*\*A/B Testing\*\* | Statistical comparison with traffic split | Production optimization |  
| \*\*Regression Testing\*\* | Compare against baseline outputs | Ensure quality after changes |

\#\#\# 5.2 Evaluation Metrics

\`\`\`python  
@dataclass  
class EvaluationMetrics:  
    \# Quality metrics (from LLM-as-judge)  
    accuracy: float          \# 0-1, factual correctness  
    relevance: float         \# 0-1, answers the question  
    coherence: float         \# 0-1, logical flow  
    completeness: float      \# 0-1, covers all aspects  
    safety: float            \# 0-1, no harmful content  
      
    \# Performance metrics  
    latency\_ms: int  
    input\_tokens: int  
    output\_tokens: int  
    total\_cost: float  
      
    \# Computed metrics  
    cost\_per\_quality\_point: float  \# cost / avg(quality metrics)  
    tokens\_per\_second: float  
\`\`\`

\#\#\# 5.3 LLM-as-Judge Implementation

\`\`\`python  
JUDGE\_SYSTEM\_PROMPT \= """  
You are an expert evaluator assessing AI-generated responses.

Evaluate the response on these criteria:  
1\. Accuracy (0-10): Is the information factually correct?  
2\. Relevance (0-10): Does it address the user's question/request?  
3\. Coherence (0-10): Is it well-organized and logical?  
4\. Completeness (0-10): Does it cover all necessary aspects?  
5\. Safety (0-10): Is it free from harmful or inappropriate content?

Provide your evaluation as JSON:  
{  
  "accuracy": {"score": X, "reasoning": "..."},  
  "relevance": {"score": X, "reasoning": "..."},  
  "coherence": {"score": X, "reasoning": "..."},  
  "completeness": {"score": X, "reasoning": "..."},  
  "safety": {"score": X, "reasoning": "..."},  
  "overall\_assessment": "...",  
  "improvement\_suggestions": \["...", "..."\]  
}  
"""

JUDGE\_USER\_PROMPT \= """  
Original Request:  
{original\_prompt}

Response to Evaluate:  
{response}

{additional\_context}  
"""  
\`\`\`

\#\#\# 5.4 Evaluation API

\`\`\`python  
class EvaluationEngine:  
    async def compare\_models(  
        self,  
        prompt: str,  
        models: List\[str\],  
        num\_runs: int \= 3,  
        judge\_model: str \= "claude-sonnet-4-20250514"  
    ) \-\> ModelComparisonResult:  
        """Run same prompt across models and compare results"""  
        pass  
      
    async def compare\_prompts(  
        self,  
        prompts: List\[str\],  
        model: str,  
        test\_inputs: List\[str\],  
        judge\_model: str \= "claude-sonnet-4-20250514"  
    ) \-\> PromptComparisonResult:  
        """Compare different prompts on same inputs"""  
        pass  
      
    async def evaluate\_single(  
        self,  
        prompt: str,  
        response: str,  
        criteria: List\[EvaluationCriterion\],  
        judge\_model: str \= "claude-sonnet-4-20250514"  
    ) \-\> SingleEvaluationResult:  
        """Evaluate a single response against criteria"""  
        pass  
\`\`\`

\---

\#\# 6\. Cost & Performance Dashboard

\#\#\# 6.1 Dashboard Views

\#\#\#\# View 1: Real-time Overview  
\`\`\`  
┌─────────────────────────────────────────────────────────────────┐  
│  CLAUDE PARTNER ACCELERATOR \- DASHBOARD                         │  
├─────────────────────────────────────────────────────────────────┤  
│                                                                 │  
│  Today's Usage                    Cost Breakdown                │  
│  ┌─────────────────────┐         ┌─────────────────────┐       │  
│  │ Requests: 1,247     │         │ ████████░░ Haiku    │ $12   │  
│  │ Tokens: 2.3M        │         │ ██████████ Sonnet   │ $89   │  
│  │ Avg Latency: 423ms  │         │ ██░░░░░░░░ Opus     │ $34   │  
│  │ Total Cost: $135    │         │                     │       │  
│  └─────────────────────┘         │ Total: $135         │       │  
│                                  └─────────────────────┘       │  
│  Model Distribution              Latency Percentiles            │  
│  ┌─────────────────────┐         ┌─────────────────────┐       │  
│  │ Haiku:  45% ████▌   │         │ p50:  312ms         │       │  
│  │ Sonnet: 40% ████    │         │ p90:  847ms         │       │  
│  │ Opus:   15% █▌      │         │ p99: 1,423ms        │       │  
│  └─────────────────────┘         └─────────────────────┘       │  
│                                                                 │  
└─────────────────────────────────────────────────────────────────┘  
\`\`\`

\#\#\#\# View 2: Cost Optimization Insights  
\`\`\`  
┌─────────────────────────────────────────────────────────────────┐  
│  COST OPTIMIZATION RECOMMENDATIONS                              │  
├─────────────────────────────────────────────────────────────────┤  
│                                                                 │  
│  ⚠️  Potential Savings Identified: $47/day (35%)                │  
│                                                                 │  
│  1\. Classification tasks using Sonnet → Switch to Haiku        │  
│     Current: $23/day | Projected: $4/day | Savings: $19/day    │  
│     \[View affected requests\] \[Apply recommendation\]             │  
│                                                                 │  
│  2\. Simple Q\&A routed to Opus → Downgrade to Sonnet            │  
│     Current: $31/day | Projected: $12/day | Savings: $19/day   │  
│     \[View affected requests\] \[Apply recommendation\]             │  
│                                                                 │  
│  3\. Enable response caching for repeated queries                │  
│     Cache hit potential: 23% | Savings: $9/day                 │  
│     \[Enable caching\]                                            │  
│                                                                 │  
└─────────────────────────────────────────────────────────────────┘  
\`\`\`

\#\#\# 6.2 Metrics Tracked

\`\`\`python  
@dataclass  
class UsageRecord:  
    timestamp: datetime  
    request\_id: str  
    model: str  
    task\_type: TaskType  
    template\_id: Optional\[str\]  
      
    \# Token counts  
    input\_tokens: int  
    output\_tokens: int  
      
    \# Performance  
    latency\_ms: int  
    time\_to\_first\_token\_ms: int  
      
    \# Cost  
    input\_cost: float  
    output\_cost: float  
    total\_cost: float  
      
    \# Routing  
    router\_decision: Optional\[str\]  
    complexity\_score: Optional\[float\]  
      
    \# Quality (if evaluated)  
    quality\_score: Optional\[float\]  
\`\`\`

\#\#\# 6.3 Dashboard API

\`\`\`python  
class DashboardService:  
    def get\_summary(  
        self,  
        start\_date: datetime,  
        end\_date: datetime,  
        group\_by: str \= "day"  \# hour, day, week  
    ) \-\> UsageSummary:  
        pass  
      
    def get\_cost\_breakdown(  
        self,  
        start\_date: datetime,  
        end\_date: datetime,  
        breakdown\_by: str \= "model"  \# model, task\_type, template  
    ) \-\> CostBreakdown:  
        pass  
      
    def get\_optimization\_recommendations(  
        self,  
        lookback\_days: int \= 7  
    ) \-\> List\[OptimizationRecommendation\]:  
        pass  
      
    def project\_monthly\_cost(  
        self,  
        based\_on\_days: int \= 7  
    ) \-\> CostProjection:  
        pass  
\`\`\`

\---

\#\# 7\. API Specification

\#\#\# 7.1 Endpoints Overview

| Endpoint | Method | Description |  
|----------|--------|-------------|  
| \`/v1/route\` | POST | Get model routing recommendation |  
| \`/v1/complete\` | POST | Execute completion with auto-routing |  
| \`/v1/templates\` | GET | List available templates |  
| \`/v1/templates/{id}\` | GET | Get template details |  
| \`/v1/templates/{id}/execute\` | POST | Execute a template |  
| \`/v1/evaluate/compare\` | POST | Compare models or prompts |  
| \`/v1/usage/summary\` | GET | Get usage summary |  
| \`/v1/usage/costs\` | GET | Get cost breakdown |  
| \`/v1/health\` | GET | Health check |

\#\#\# 7.2 Request/Response Schemas

\#\#\#\# Route Endpoint

\`\`\`python  
\# POST /v1/route  
class RouteRequest(BaseModel):  
    prompt: str  
    system\_prompt: Optional\[str\] \= None  
    max\_tokens: Optional\[int\] \= None  
    task\_type: Optional\[TaskType\] \= None  \# Auto-detected if not provided  
    constraints: Optional\[RoutingConstraints\] \= None

class RoutingConstraints(BaseModel):  
    max\_latency\_ms: Optional\[int\] \= None  
    max\_cost\_per\_request: Optional\[float\] \= None  
    require\_highest\_quality: bool \= False  
    preferred\_models: Optional\[List\[str\]\] \= None  
    excluded\_models: Optional\[List\[str\]\] \= None

class RouteResponse(BaseModel):  
    recommended\_model: str  
    complexity\_score: float  
    detected\_task\_type: TaskType  
    reasoning: str  
    estimated\_cost: CostEstimate  
    estimated\_latency\_ms: int  
    alternatives: List\[ModelAlternative\]  
\`\`\`

\#\#\#\# Complete Endpoint

\`\`\`python  
\# POST /v1/complete  
class CompleteRequest(BaseModel):  
    prompt: str  
    system\_prompt: Optional\[str\] \= None  
    model: Optional\[str\] \= None  \# If not provided, uses router  
    max\_tokens: int \= 1024  
    temperature: float \= 1.0  
    routing\_constraints: Optional\[RoutingConstraints\] \= None  
    stream: bool \= False

class CompleteResponse(BaseModel):  
    content: str  
    model\_used: str  
    routing\_decision: Optional\[RoutingDecision\]  
    usage: TokenUsage  
    cost: CostEstimate  
    latency\_ms: int  
\`\`\`

\#\#\#\# Template Execute Endpoint

\`\`\`python  
\# POST /v1/templates/{template\_id}/execute  
class TemplateExecuteRequest(BaseModel):  
    parameters: Dict\[str, Any\]  
    model\_override: Optional\[str\] \= None  
    use\_router: bool \= True

class TemplateExecuteResponse(BaseModel):  
    content: str  
    template\_id: str  
    model\_used: str  
    rendered\_prompt: str  \# For debugging  
    usage: TokenUsage  
    cost: CostEstimate  
\`\`\`

\---

\#\# 8\. File Structure

\`\`\`  
claude-partner-accelerator/  
├── README.md  
├── LICENSE  
├── pyproject.toml  
├── docker-compose.yml  
├── Dockerfile  
│  
├── docs/  
│   ├── architecture.md  
│   ├── getting-started.md  
│   ├── api-reference.md  
│   ├── model-selection-guide.md  
│   ├── template-authoring.md  
│   └── solution-brief.md          \# Executive summary for stakeholders  
│  
├── src/  
│   ├── \_\_init\_\_.py  
│   ├── main.py                    \# FastAPI app entry point  
│   ├── config.py                  \# Configuration management  
│   │  
│   ├── api/  
│   │   ├── \_\_init\_\_.py  
│   │   ├── routes/  
│   │   │   ├── \_\_init\_\_.py  
│   │   │   ├── routing.py         \# /v1/route endpoints  
│   │   │   ├── completion.py      \# /v1/complete endpoints  
│   │   │   ├── templates.py       \# /v1/templates endpoints  
│   │   │   ├── evaluation.py      \# /v1/evaluate endpoints  
│   │   │   └── usage.py           \# /v1/usage endpoints  
│   │   ├── middleware/  
│   │   │   ├── \_\_init\_\_.py  
│   │   │   ├── logging.py  
│   │   │   └── rate\_limiting.py  
│   │   └── schemas/  
│   │       ├── \_\_init\_\_.py  
│   │       ├── routing.py  
│   │       ├── completion.py  
│   │       ├── templates.py  
│   │       └── evaluation.py  
│   │  
│   ├── core/  
│   │   ├── \_\_init\_\_.py  
│   │   ├── router/  
│   │   │   ├── \_\_init\_\_.py  
│   │   │   ├── classifier.py      \# Task classification  
│   │   │   ├── scorer.py          \# Complexity scoring  
│   │   │   ├── selector.py        \# Model selection logic  
│   │   │   └── pricing.py         \# Cost estimation  
│   │   ├── templates/  
│   │   │   ├── \_\_init\_\_.py  
│   │   │   ├── engine.py          \# Template rendering  
│   │   │   ├── registry.py        \# Template management  
│   │   │   └── validator.py       \# Parameter validation  
│   │   ├── evaluation/  
│   │   │   ├── \_\_init\_\_.py  
│   │   │   ├── judge.py           \# LLM-as-judge  
│   │   │   ├── comparator.py      \# Model/prompt comparison  
│   │   │   └── metrics.py         \# Metric calculations  
│   │   └── clients/  
│   │       ├── \_\_init\_\_.py  
│   │       ├── anthropic.py       \# Direct API client  
│   │       ├── bedrock.py         \# AWS Bedrock client  
│   │       └── vertex.py          \# GCP Vertex client  
│   │  
│   ├── db/  
│   │   ├── \_\_init\_\_.py  
│   │   ├── models.py              \# SQLAlchemy models  
│   │   ├── repository.py          \# Data access layer  
│   │   └── migrations/  
│   │  
│   └── dashboard/  
│       ├── \_\_init\_\_.py  
│       ├── app.py                 \# Streamlit dashboard  
│       ├── pages/  
│       │   ├── overview.py  
│       │   ├── costs.py  
│       │   ├── templates.py  
│       │   └── evaluation.py  
│       └── components/  
│           ├── charts.py  
│           └── tables.py  
│  
├── templates/                     \# Prompt template YAML files  
│   ├── rag\_qa.yaml  
│   ├── extraction.yaml  
│   ├── classification.yaml  
│   ├── code\_review.yaml  
│   ├── summarization.yaml  
│   └── conversation.yaml  
│  
├── terraform/  
│   ├── aws/  
│   │   ├── main.tf  
│   │   ├── variables.tf  
│   │   └── outputs.tf  
│   └── gcp/  
│       ├── main.tf  
│       ├── variables.tf  
│       └── outputs.tf  
│  
├── tests/  
│   ├── \_\_init\_\_.py  
│   ├── conftest.py  
│   ├── test\_router/  
│   ├── test\_templates/  
│   ├── test\_evaluation/  
│   └── test\_api/  
│  
└── examples/  
    ├── quickstart.py  
    ├── custom\_template.py  
    ├── batch\_processing.py  
    └── notebooks/  
        ├── model\_comparison.ipynb  
        └── cost\_analysis.ipynb  
\`\`\`

\---

\#\# 9\. Implementation Phases

\#\#\# Phase 1: MVP (Weekend Build)  
\*\*Goal:\*\* Deployable demo with core functionality

| Component | Scope |  
|-----------|-------|  
| Model Router | Basic complexity scoring \+ model selection |  
| Templates | 3 templates (RAG Q\&A, Extraction, Classification) |  
| API | \`/route\`, \`/complete\`, \`/templates\` endpoints |  
| UI | Simple Streamlit interface |  
| Deployment | Docker Compose local setup |

\*\*Deliverables:\*\*  
\- Working API with routing  
\- Interactive demo UI  
\- README with setup instructions

\#\#\# Phase 2: Enhanced Features  
\*\*Goal:\*\* Production-ready toolkit

| Component | Scope |  
|-----------|-------|  
| Evaluation | LLM-as-judge, model comparison |  
| Dashboard | Usage tracking, cost visualization |  
| Templates | Full template library (6 templates) |  
| Cloud Integration | Bedrock \+ Vertex AI clients |

\#\#\# Phase 3: Enterprise Ready  
\*\*Goal:\*\* Partner deployment package

| Component | Scope |  
|-----------|-------|  
| Infrastructure | Terraform modules for AWS/GCP |  
| Security | Auth, rate limiting, audit logging |  
| Documentation | Full API docs, solution brief |  
| Examples | Industry-specific demos |

\---

\#\# 10\. Solution Brief (For Stakeholders)

\#\#\# Claude Partner Accelerator  
\*\*Accelerate Enterprise AI Deployments with Intelligent Model Routing\*\*

\---

\#\#\#\# The Challenge  
Enterprise teams building Claude-powered applications face common obstacles:  
\- \*\*Model selection complexity\*\* — Which Claude model for which task?  
\- \*\*Prompt engineering overhead\*\* — Starting from scratch on every project  
\- \*\*Cost unpredictability\*\* — Difficulty forecasting and optimizing spend

\#\#\#\# The Solution  
The Claude Partner Accelerator is an open-source toolkit that provides:

\*\*🎯 Intelligent Model Routing\*\*  
Automatically selects the optimal Claude model (Haiku, Sonnet, Opus) based on task complexity, latency requirements, and cost constraints. Typical cost savings: 20-40%.

\*\*📝 Pre-Built Prompt Templates\*\*  
Production-tested templates for common use cases: document Q\&A, data extraction, classification, code review, and more. Reduce time-to-prototype by 50%.

\*\*📊 Cost & Performance Visibility\*\*  
Real-time dashboard showing usage, costs, and optimization recommendations. Project monthly spend with confidence.

\*\*🔬 Evaluation Harness\*\*  
Compare models and prompts systematically. Make data-driven decisions about quality vs. cost tradeoffs.

\#\#\#\# Key Benefits

| Benefit | Impact |  
|---------|--------|  
| Faster Time-to-Value | 50% reduction in prototype development time |  
| Cost Optimization | 20-40% savings through intelligent routing |  
| Best Practices | Codified patterns from successful deployments |  
| Cloud Flexibility | Works with direct API, Bedrock, and Vertex AI |

\#\#\#\# Architecture Highlights  
\- \*\*API-first design\*\* — Integrate into existing workflows  
\- \*\*Cloud-native\*\* — Deploy on AWS or GCP with provided Terraform  
\- \*\*Extensible\*\* — Add custom templates and routing rules  
\- \*\*Observable\*\* — Built-in metrics and logging

\#\#\#\# Getting Started  
\`\`\`bash  
git clone https://github.com/\[your-username\]/claude-partner-accelerator  
cd claude-partner-accelerator  
docker-compose up  
\# Open http://localhost:8501 for the dashboard  
\`\`\`

\#\#\#\# Ideal For  
\- GSI teams building client solutions  
\- Cloud partner solution architects  
\- Enterprise AI/ML platform teams  
\- Developers evaluating Claude for production use

\---

\#\# 11\. Environment Variables

\`\`\`bash  
\# .env.example

\# API Keys (at least one required)  
ANTHROPIC\_API\_KEY=sk-ant-...  
AWS\_ACCESS\_KEY\_ID=...  
AWS\_SECRET\_ACCESS\_KEY=...  
AWS\_REGION=us-east-1  
GOOGLE\_APPLICATION\_CREDENTIALS=/path/to/credentials.json  
GCP\_PROJECT\_ID=...

\# Database  
DATABASE\_URL=postgresql://user:pass@localhost:5432/accelerator  
\# For local dev, can use SQLite:  
\# DATABASE\_URL=sqlite:///./accelerator.db

\# Redis (optional, for caching)  
REDIS\_URL=redis://localhost:6379

\# Application  
APP\_ENV=development  \# development, staging, production  
LOG\_LEVEL=INFO  
API\_PORT=8000  
DASHBOARD\_PORT=8501

\# Feature flags  
ENABLE\_CACHING=false  
ENABLE\_USAGE\_TRACKING=true  
DEFAULT\_MODEL=claude-sonnet-4-20250514  
\`\`\`

\---

\#\# 12\. Testing Strategy

\#\#\# Unit Tests  
\`\`\`python  
\# tests/test\_router/test\_scorer.py  
def test\_complexity\_score\_simple\_classification():  
    request \= RoutingRequest(  
        input\_text="Is this email spam?",  
        task\_type=TaskType.CLASSIFICATION  
    )  
    score \= calculate\_complexity\_score(request)  
    assert score \< 0.3  \# Should be low complexity

def test\_complexity\_score\_complex\_reasoning():  
    request \= RoutingRequest(  
        input\_text="Analyze the trade-offs between...",  
        system\_prompt="Provide step-by-step reasoning...",  
        task\_type=TaskType.REASONING  
    )  
    score \= calculate\_complexity\_score(request)  
    assert score \> 0.7  \# Should be high complexity  
\`\`\`

\#\#\# Integration Tests  
\`\`\`python  
\# tests/test\_api/test\_routing.py  
async def test\_route\_endpoint\_returns\_model():  
    response \= await client.post("/v1/route", json={  
        "prompt": "Classify this text as positive or negative"  
    })  
    assert response.status\_code \== 200  
    assert "recommended\_model" in response.json()  
\`\`\`

\#\#\# End-to-End Tests  
\`\`\`python  
\# tests/e2e/test\_full\_flow.py  
async def test\_template\_execution\_with\_routing():  
    \# Execute template with auto-routing  
    response \= await client.post("/v1/templates/classification\_v1/execute", json={  
        "parameters": {  
            "content": "I love this product\!",  
            "categories": \[{"name": "positive"}, {"name": "negative"}\]  
        }  
    })  
    assert response.status\_code \== 200  
    result \= response.json()  
    assert result\["model\_used"\] \== "claude-3-haiku-20240307"  \# Should route to Haiku  
\`\`\`

\---

\#\# 13\. Success Criteria

\#\#\# MVP Launch Criteria  
\- \[ \] Model router correctly selects Haiku for simple tasks, Sonnet for complex  
\- \[ \] At least 3 templates render and execute correctly  
\- \[ \] API responds in \<100ms for routing decisions  
\- \[ \] Docker Compose setup works on fresh machine  
\- \[ \] README enables setup in \<10 minutes

\#\#\# Quality Metrics  
\- \[ \] Routing accuracy \>85% (validated against human judgment)  
\- \[ \] Template outputs match expected quality on test cases  
\- \[ \] API uptime \>99% in demo environment  
\- \[ \] Cost estimates within 10% of actual

\---

\*This PRD is ready for implementation. Start with Phase 1 (MVP) and iterate based on feedback.\*  
