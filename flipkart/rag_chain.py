# flipkart/rag_chain.py

from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_astradb import AstraDBVectorStore
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from flipkart.config import Config


class RAGChainBuilder:
    def __init__(self, api_key: str, model_name: str = "llama-3.3-70b-versatile"):
        self.llm = ChatGroq(api_key=api_key, model=model_name, temperature=0)


        # Embeddings for AstraDB
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )

    def load_vector_db(self):
        """Connect directly to AstraDB Vector Store (NO FAISS, no local save)."""

        self.db = AstraDBVectorStore(
            embedding=self.embeddings,
            collection_name="flipkart_database",
            api_endpoint=Config.ASTRA_DB_API_ENDPOINT,
            token=Config.ASTRA_DB_APPLICATION_TOKEN,
            namespace=Config.ASTRA_DB_KEYSPACE
        )

        self.retriever = self.db.as_retriever()

    def build_chain(self):
        """Build RAG Chain"""

        prompt = ChatPromptTemplate.from_template("""
You are a helpful Flipkart product recommendation assistant.
Use ONLY the provided context.

User Query: {question}
Context:
{context}

Answer:
""")

        rag_chain = (
            RunnableParallel(
                {"context": self.retriever, "question": RunnablePassthrough()}
            )
            | prompt
            | self.llm
        )

        return rag_chain
