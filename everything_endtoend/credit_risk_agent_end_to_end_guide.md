# Credit Risk Intelligence Agent - End-to-End Guide

This document is a complete, step-by-step explanation of the project from start to finish. It is written to be practical, readable, and useful for learning, building, and deploying the application.

---

## 1. What this project is

This project is a credit risk intelligence application that allows a user to ask questions in natural language and receive:
- SQL queries generated automatically,
- answers from a local DuckDB database,
- and explanations supported by retrieved knowledge documents.

In simple words, the app acts like a conversational analytics assistant for credit risk data.

---

## 2. The main idea behind the project

The system combines three important capabilities:

1. Data access
   - It connects to a local DuckDB database that contains synthetic credit-risk data.

2. Retrieval of knowledge
   - It uses embeddings and a vector database to retrieve relevant knowledge chunks from documents.

3. Natural language reasoning
   - It uses an LLM to turn user questions into SQL, explain results, and summarize findings.

This makes the application useful for both data analysis and business explanation.

---

## 3. Project structure and purpose of each folder

### Root files
- app.py: a possible entrypoint for a Python-based app experience.
- streamlit_app.py: the main Streamlit user interface.
- requirements.txt and pyproject.toml: dependencies and packaging metadata.
- README.md: basic usage instructions.

### agent folder
The agent folder contains orchestration logic.
- orchestrator.py coordinates the full workflow.
- It retrieves context, generates SQL, runs SQL, and asks the LLM to explain results.

### ingestion folder
This folder contains scripts that generate synthetic data and knowledge documents.
- generate_dataset.py creates synthetic customer and account data.
- generate_documents.py creates markdown and PDF knowledge documents.

### llm folder
This contains the LLM integration layer.
- gemini_client.py sends prompts to Gemini and returns responses.
- sql_generator.py is meant to support SQL generation logic for the brokered workflow.

### tools folder
This includes tools available to the agent.
- sql_tool.py is responsible for executing SQL against DuckDB.

### vectorstore folder
This folder handles vector-based knowledge retrieval.
- build_vector_db.py builds a Chroma vector database from PDFs.
- retriever.py searches the vector store for relevant chunks.

### data folder
The data folder stores the synthetic datasets and knowledge documents.
- csv: CSV files for customer, account, and model data.
- duckdb: the DuckDB database file.
- knowledge: markdown and PDF knowledge documents.
- schemas: schema and documentation files.

---

## 4. End-to-end workflow

### Step 1: Generate synthetic data
The first step is to generate the underlying dataset.

Why this is needed:
- The project uses synthetic data for demonstration and testing.
- It avoids dependency on real banking data.

What happens:
- The ingestion script creates customer-level data.
- It creates credit-account data.
- It builds a model dataset with derived risk features.

This provides the database tables used by the app.

### Step 2: Create knowledge documents
Knowledge documents are created from schema and documentation files.

Why this is needed:
- The agent should explain terms and logic using retrieved context.
- This improves the quality of answers.

What happens:
- Markdown files are generated from schema documents.
- PDF files are generated from the same content.
- These files are used by the vector store.

### Step 3: Build the vector database
The PDFs are processed and split into chunks.

Why this is needed:
- LLMs do not automatically know the domain context unless we provide it.
- Retrieval helps the agent ground its answers in documents.

What happens:
- PDF pages are read.
- Text is split into smaller chunks.
- Each chunk is embedded.
- Embeddings are stored in Chroma.

### Step 4: Run the Streamlit app
The Streamlit app provides a simple interface.

How it works:
- The user enters a question.
- The app sends that question to the orchestrator.
- The orchestrator gets the answer.

### Step 5: Orchestrate the workflow
The orchestrator performs the main logic.

It usually does the following:
1. Retrieve relevant knowledge chunks.
2. Ask the LLM to generate SQL.
3. Execute the SQL on DuckDB.
4. Ask the LLM to summarize the result in natural language.

This is the core business workflow of the project.

---

## 5. How each component works

### 5.1 Streamlit UI
The Streamlit app is the front end.

It provides:
- a textbox for user questions,
- a Run Query button,
- a place to display generated SQL,
- results tables,
- and the final explanation.

This is the easiest way to make the system interactive.

### 5.2 Orchestrator
The orchestrator acts like the brain of the system.

It coordinates:
- retrieval,
- SQL generation,
- execution,
- and explanation.

This is where the data-agent workflow becomes visible.

### 5.3 SQL tool
The SQL tool connects to DuckDB and runs SQL queries.

Why this matters:
- The LLM can ask questions in natural language.
- The app translates those into SQL.
- Execution happens safely against the local database.

### 5.4 Gemini integration
The Gemini client connects the project to the Gemini model.

It is responsible for:
- sending prompts,
- receiving model output,
- and returning readable answers.

### 5.5 Vector store retrieval
The retriever searches the knowledge base.

It helps the system answer questions like:
- What does a variable mean?
- How is the model built?
- What is the difference between CoreV2 and DataX variables?

This is especially useful when the answer depends on domain knowledge, not just the database.

---

## 6. LangChain and LangGraph concepts

Although this project does not yet fully implement LangChain or LangGraph, these technologies can be used to make the system more structured and production-ready.

### LangChain idea
LangChain can be used to build a pipeline of steps such as:
- prompt templates,
- retrievers,
- tool calling,
- and response formatting.

A LangChain approach could structure the workflow as:
1. Input question.
2. Retrieve documents.
3. Generate SQL.
4. Execute SQL.
5. Summarize findings.

### LangGraph idea
LangGraph can be used to model this as a graph of states and transitions.

For example:
- Start -> Classify intent
- If SQL needed -> Generate SQL
- Execute SQL
- If documents needed -> Retrieve knowledge
- Generate answer
- Finish

This becomes powerful when the workflow has branching logic, retries, human-in-the-loop checks, or multi-step reasoning.

### Why these are useful
LangChain and LangGraph help you:
- make workflows more maintainable,
- separate concerns clearly,
- add retries and validation,
- and scale from a demo to a real multi-agent system.

### Suggested evolution path
A future version could use:
- LangChain for prompt and tool orchestration,
- LangGraph for stateful multi-step execution,
- and a memory layer for conversational context.

---

## 7. Deployment topics

### Local deployment
You can run the Streamlit app locally using:
- Python environment setup,
- dependency installation,
- and the streamlit command.

### Environment variables
The project depends on environment variables such as:
- GEMINI_API_KEY

This must be set properly for the LLM integration to work.

### Docker deployment
The project can be containerized using Docker.

This is useful because it makes the app easier to deploy on:
- cloud hosting platforms,
- internal servers,
- or container-based environments.

### Cloud deployment
The app can be deployed to:
- Streamlit Community Cloud,
- Azure App Service,
- AWS ECS or App Runner,
- Google Cloud Run,
- or other container platforms.

### Production considerations
For a real deployment, you should consider:
- secure secret management,
- logging and monitoring,
- model timeout handling,
- fallback behavior when the LLM fails,
- and database persistence.

---

## 8. Best practices for making this project stronger

1. Add proper error handling
   - Handle missing database files.
   - Handle LLM failures gracefully.
   - Handle invalid SQL safely.

2. Add validation before execution
   - Only allow read-only SQL.
   - Check the generated query before running it.

3. Improve retrieval quality
   - Use better chunking.
   - Use richer metadata.
   - Add document ranking.

4. Add observability
   - Log prompts and responses.
   - Track latency and failures.

5. Introduce a proper agent framework
   - Move toward LangChain or LangGraph if you want a more enterprise-grade system.

6. Make the UI clearer
   - Add tabs for SQL, results, and explanation.
   - Add sample questions.
   - Add charts for insights.

---

## 9. Summary

This project is a strong example of a retrieval-augmented data assistant.

It combines:
- synthetic data generation,
- database querying,
- vector search,
- LLM reasoning,
- and a simple UI.

With some upgrades, it can become a robust enterprise-grade AI analytics agent.

---

## 10. Recommended next steps

If you want to improve the project further, the best next steps are:
1. Add LangChain-based workflow components.
2. Add LangGraph state machines for multi-step reasoning.
3. Improve the UI with richer visualization.
4. Add deployment automation with Docker and CI/CD.
5. Add tests for SQL generation, retrieval, and UI behavior.
