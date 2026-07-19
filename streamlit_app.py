import streamlit as st
from agent.orchestrator import orchestrate

st.set_page_config(
    page_title="Credit Risk Intelligence Agent",
    layout="wide",
)

st.title("Credit Risk Intelligence Agent")
st.markdown(
    "Use this app to ask natural-language credit risk questions, generate DuckDB SQL, "
    "and get an explanation backed by knowledge chunks."
)

question = st.text_area("Enter your question", height=120)

if st.button("Run Query"):
    if not question.strip():
        st.warning("Please enter a question before running the agent.")
    else:
        with st.spinner("Generating SQL and retrieving results..."):
            try:
                output = orchestrate(question)
            except Exception as exc:
                st.error(f"Error: {exc}")
            else:
                st.subheader("Generated SQL")
                st.code(output["sql"], language="sql")

                if output["sql_raw"] and output["sql_raw"].strip().upper() != "NO_SQL":
                    st.markdown("**Raw model output:**")
                    st.text(output["sql_raw"])

                if output["results_df"] is not None and not output["results_df"].empty:
                    st.subheader("Query Results")
                    st.dataframe(output["results_df"], use_container_width=True)
                else:
                    st.info("No SQL was executed or the query returned no rows.")

                st.subheader("Agent Explanation")
                st.write(output["explanation"])

                if output["chunks"]:
                    st.subheader("Retrieved Knowledge Chunks")
                    for idx, chunk in enumerate(output["chunks"], start=1):
                        st.markdown(f"**Chunk {idx}:** {chunk['source']} (chunk {chunk['chunk']})")
                        st.write(chunk["content"])
