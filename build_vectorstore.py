# build_vectorstore.py

from flipkart.data_ingestion import DataIngestor

def build_vectorstore():
    print("🔄 Building AstraDB Vectorstore...")

    ingestor = DataIngestor()
    vstore = ingestor.ingest(load_existing=False)

    print("✅ Ingestion completed. Data saved to AstraDB!")

if __name__ == "__main__":
    build_vectorstore()
