# AI-Powered Customer Support Agent

An AI-powered customer support system built using **LangGraph, Deep Agents, MCP, RAG, and Gemini**. The agent handles customer queries, retrieves policy information, checks orders, manages refund requests, and enforces human approval before refund execution.

## Key Features

- **Conversational AI:** Handles customer support queries using LLMs.
- **RAG:** Retrieves relevant information from return, refund, and shipping policies.
- **Order Management:** Looks up orders and checks refund eligibility through MCP tools.
- **Human-in-the-Loop:** Requires explicit human approval before executing refunds.
- **Persistent Customer Memory:** Stores customer preferences using SQLite.
- **Security Guardrails:** Handles prompt injection, out-of-scope requests, and unauthorized refund attempts.
- **Evaluation:** Uses RAGAS and golden test cases to evaluate answer quality.
- **Observability:** Uses LangSmith for tracing and debugging.
- **Email Integration:** Uses Gmail to send refund approval requests.

## Architecture

```text
Customer
   |
   v
Support Agent (LangGraph)
   |
   +---- Input Guardrails
   |
   +---- Intent Classification
   |
   +---- Policy Retrieval (RAG + FAISS)
   |
   +---- Customer Memory (SQLite)
   |
   +---- MCP Tools
   |       |
   |       +---- Order Lookup
   |       +---- Refund Eligibility
   |       +---- Refund Execution
   |
   +---- Human Approval (Gmail)
   |
   +---- Output Guardrails
   |
   v
Customer Response

Evaluation: RAGAS
Tracing: LangSmith
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Framework | LangGraph, Deep Agents |
| LLM Integration | Google Gemini, LiteLLM |
| RAG | FAISS, Gemini Embeddings |
| Tool Integration | Model Context Protocol (MCP) |
| Database | SQLite |
| Email Integration | Gmail API |
| Evaluation | RAGAS |
| Observability | LangSmith |
| Testing | Pytest |

## Project Structure

```text
CustomerSupportAgent/
├── docs/
├── evaluation/
│   ├── goldens.json
│   ├── run_ragas.py
│   └── validate_goldens.py
├── knowledge_base/
│   └── policies/
├── mcp_server/
│   └── order_server.py
├── screenshots/
├── src/
│   ├── support_agent.py
│   ├── deep_agent_demo.py
│   ├── refund_workflow.py
│   ├── refund_runner.py
│   ├── approval_email.py
│   ├── approval_handler.py
│   ├── approval_store.py
│   ├── customer_memory.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── knowledge_base.py
│   ├── mcp_client.py
│   └── order_tools.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd CustomerSupportAgent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as the reference.

Add the required Gemini, Gmail, and LangSmith configuration values.

**Never commit API keys, OAuth credentials, or tokens.**

### 5. Run the support agent

```bash
python -m src.support_agent
```

Use the module's existing interactive entry point or invocation pattern.

## Evaluation

Validate the golden dataset:

```bash
python -m evaluation.validate_goldens
```

Run the RAGAS evaluation:

```bash
python -m evaluation.run_ragas
```

## Tests

Run automated tests:

```bash
pytest -q
```

## Refund Approval and Security

Refund execution is protected by a human approval workflow.

1. The agent looks up the order.
2. Refund eligibility is checked.
3. The customer is asked for confirmation where required.
4. An approval request is sent to the designated approver.
5. The approval decision is recorded.
6. The workflow resumes and validates the approval before execution.

Refund execution is simulated in this project. No real payment transactions are performed.

## Limitations

- Uses sample order data.
- Requires configured API credentials for external integrations.
- Gmail integration requires OAuth authorization.
- Model responses depend on external LLM availability and rate limits.
- Refund execution is simulated, not connected to a real payment gateway.
- This is an engineering capstone, not a production-ready commercial deployment.

## Future Enhancements

- FastAPI backend and user interface.
- Production database integration.
- Docker-based deployment.
- Authentication and role-based access control.
- Advanced monitoring and performance evaluation.
- CI/CD pipeline and cloud deployment.

## Disclaimer

This project is developed for educational and engineering demonstration purposes. It uses simulated customer orders and refund operations.

## Git Version Control

This project is maintained using Git and GitHub for version control.