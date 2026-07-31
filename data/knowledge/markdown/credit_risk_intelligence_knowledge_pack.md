# Credit Risk Intelligence Knowledge Pack

This document is a complete guide to the credit risk intelligence agent. It explains the purpose of the project, the step-by-step workflow, the main modules, the role of retrieval and LLMs, and the deployment options.

## 1. What this project does
This project combines three important ingredients:
- A synthetic credit-risk dataset stored in DuckDB.
- A retrieval layer based on Chroma vector search for domain knowledge.
- A Gemini-powered assistant that turns natural-language questions into SQL and explanations.

The goal is simple: a user can ask a business question such as “Which customers have high utilization?” and receive a SQL query, results, and an explanation grounded in documentation and data.

## 2. End-to-end workflow
The system works in a clear sequence:
1. The user enters a question in the Streamlit interface.
2. The orchestrator sends the question to the retrieval layer.
3. Relevant knowledge chunks are fetched from the vector database.
4. The SQL generator uses the schema and the user question to create a DuckDB query.
5. The SQL tool executes the query safely against the local database.
6. The LLM summarizes the results in plain English and ties them back to the retrieved knowledge.

This design makes the app useful for both analytics and explanation.

## 3. Step-by-step architecture
### Step 1: Prepare the data
The project starts with synthetic data generation. The scripts under the ingestion folder create customer, account, and model datasets. These files are stored in the data folder and are used as the demo data source.

### Step 2: Define the database schema
The schema documents in the data/schemas folder explain the tables and variables used by the application. This is important because the LLM needs a reliable schema to generate valid SQL.

### Step 3: Build the knowledge base
The knowledge documents and the PDF assets are generated first. These documents are used as grounding context when the agent answers questions. They help explain the business context, definitions, and modeling assumptions.

### Step 4: Create the vector store
The vector store is built from the PDF knowledge files. Chroma stores embeddings of text chunks so the app can retrieve the most relevant context for a user question.

### Step 5: Generate SQL from natural language
The SQL generator uses Gemini and the database schema to produce a query. The design is intentionally conservative: the app only allows read-only SELECT or WITH queries.

### Step 6: Execute the query
The SQL tool connects to DuckDB and runs the generated SQL. Results are returned as a DataFrame and then converted into text for LLM reasoning.

### Step 7: Explain the result
The orchestrator combines:
- the SQL
- the query result
- the retrieved knowledge chunks

Then it asks the LLM for a human-readable explanation. This gives users both the answer and the reasoning trail.

## 4. Main modules and their purpose
- Streamlit UI: The app interface where users ask questions and view results.
- Orchestrator: The control logic that coordinates retrieval, SQL generation, execution, and explanation.
- Gemini client: Handles the LLM calls for answers and summarization.
- SQL generator: Converts the question into SQL using prompt design and schema context.
- SQL tool: Executes queries against DuckDB safely.
- Retriever: Searches Chroma for the most relevant context chunks.
- Ingestion scripts: Create synthetic data and documents used by the system.

## 5. Why this architecture is useful
This project is a strong example of an AI data assistant because it combines:
- structured data access through SQL
- unstructured knowledge through retrieval
- explainability through grounded answers
- a simple user interface through Streamlit

That combination makes it practical for demos, internal analytics, and education.

## 6. LangChain and LangGraph perspective
Although the current repository does not directly depend on LangChain or LangGraph, the project follows the same concepts.

### LangChain-style role
LangChain is commonly used for:
- document loading
- text splitting
- prompt templates
- tool calling
- retrieval-augmented generation

This repository already uses the same ideas manually through:
- knowledge documents
- Chroma retrieval
- prompt-based SQL generation
- tool-based execution

### LangGraph-style role
LangGraph is useful when you want a stateful multi-step agent workflow. A more advanced version of this project could be modeled as a graph with nodes such as:
1. Classify the user request
2. Retrieve knowledge
3. Generate SQL
4. Execute SQL
5. Explain the result
6. Handle fallback or error states

In other words, LangGraph would help make the workflow more explicit, modular, and easier to extend.

## 7. Deployment topics
### Local deployment
Run the app locally with Streamlit after installing dependencies and setting the Gemini API key.

### Docker deployment
The repository includes a Dockerfile and can be containerized for consistent deployment across environments.

### Cloud deployment
For production or public demos, the app can be deployed on Streamlit Community Cloud or a cloud container service. The key requirement is to provide the Gemini API key securely as a secret environment variable.

### Important deployment checklist
- Store the Gemini API key securely.
- Ensure the DuckDB database file exists.
- Ensure the Chroma vector database exists or rebuild it if needed.
- Keep the app and data sources accessible to the hosting platform.
- Use logging and monitoring for production use.

## 8. Best practices
- Keep prompts explicit and structured.
- Limit SQL to read-only queries.
- Use retrieval to ground explanations in trusted documents.
- Keep the data schema clear and documented.
- Test the workflow with real questions before sharing it widely.

## 9. Summary
This project is a practical example of an AI-powered credit-risk assistant. It connects natural language, SQL, vector search, and LLM reasoning into one flow. With a few enhancements, it can evolve into a more robust agent system using LangChain-style abstractions and LangGraph-based orchestration.
