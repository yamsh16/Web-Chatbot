import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()  # reads GROQ_API_KEY and TAVILY_API_KEY from a local .env file

groq_key = os.environ.get("GROQ_API_KEY", "")
tavily_key = os.environ.get("TAVILY_API_KEY", "")

st.set_page_config(page_title="Web Search Chatbot", page_icon="🔎", layout="centered")

# ---------- Sidebar: setup ----------
with st.sidebar:
    st.header("Setup")
    if groq_key and tavily_key:
        st.success("API keys loaded from .env")
    else:
        missing = [
            name
            for name, val in [("GROQ_API_KEY", groq_key), ("TAVILY_API_KEY", tavily_key)]
            if not val
        ]
        st.error(f"Missing from .env: {', '.join(missing)}")
        st.caption(
            "Create a `.env` file next to app.py (see `.env.example`). "
            "Both keys are free, no credit card. "
            "[Get a Groq key](https://console.groq.com/keys) · "
            "[Get a Tavily key](https://app.tavily.com)"
        )
    model = st.selectbox(
        "Model",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        help="70b is smarter and still fast. 8b is fastest if you hit rate limits.",
    )
    num_results = st.slider("Search results to use", 3, 8, 5)
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

st.title("🔎 Web Search Chatbot")
st.caption("Ask a question. It searches the live web, then answers with sources.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Replay past turns
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ---------- Helpers ----------
def search_web(query, api_key, max_results=5):
    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results, include_answer=False)
    return response.get("results", [])


def build_context(results):
    blocks = []
    for i, r in enumerate(results, start=1):
        blocks.append(f"[{i}] {r.get('title', 'Untitled')}\nURL: {r.get('url', '')}\n{r.get('content', '')}")
    return "\n\n".join(blocks)


def ask_groq(api_key, model, question, context):
    client = Groq(api_key=api_key)
    system_prompt = (
        "You are a helpful research assistant. Answer the user's question using ONLY "
        "the numbered search results given as context. Cite sources inline like [1], [2] "
        "next to the claims they support. If the results don't contain a clear answer, "
        "say so honestly instead of guessing."
    )
    user_prompt = f"Search results:\n\n{context}\n\nQuestion: {question}"
    return client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        stream=True,
    )


# ---------- Main chat loop ----------
question = st.chat_input("Ask me anything...")

if question:
    if not groq_key or not tavily_key:
        st.error("Add GROQ_API_KEY and TAVILY_API_KEY to your .env file first, both are free.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the web..."):
                results = search_web(question, tavily_key, num_results)
                context = build_context(results)
        except Exception as e:
            st.error(f"Search failed: {e}")
            st.stop()

        placeholder = st.empty()
        full_response = ""
        try:
            stream = ask_groq(groq_key, model, question, context)
            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                full_response += delta
                placeholder.markdown(full_response + "▌")
            placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"Answer generation failed: {e}")
            st.stop()

        if results:
            with st.expander("Sources"):
                for i, r in enumerate(results, start=1):
                    st.markdown(f"{i}. [{r.get('title', r.get('url'))}]({r.get('url')})")

    st.session_state.messages.append({"role": "assistant", "content": full_response})
