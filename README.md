# 🛒 Flipkart Product Recommendation Chatbot

A RAG (Retrieval-Augmented Generation) chatbot that recommends Flipkart products by answering questions in natural language. It retrieves relevant customer reviews from **Astra DB**, then uses **Llama 3.3 70B on Groq** to generate answers grounded only in the retrieved context. Served with **Flask**, containerised with **Docker**, deployable on **Kubernetes**, and monitored with **Prometheus** and **Grafana**.

---

## 📌 Overview

Instead of keyword search, users ask things like *"Which headphones have good bass and battery life?"*. The system:

1. Converts the question into an embedding and retrieves the most similar product reviews from Astra DB.
2. Passes the retrieved reviews and the question to an LLM via a prompt that instructs it to use **only** the provided context.
3. Returns a conversational recommendation in the chat UI.

## ✨ Features

- 💬 Chat-style product recommendations in the browser
- 🔎 Semantic search over Flipkart product reviews using a cloud vector database
- ⚡ Fast, deterministic LLM responses (Groq, `temperature=0`)
- 🧠 Context-grounded answers to reduce hallucination
- 🌐 Flask backend with an AJAX chat frontend
- 🐳 Docker support
- ☸️ Kubernetes deployment manifest
- 📈 Prometheus metrics and Grafana dashboards

## 🏗️ Architecture

```
                 ┌────────────────────────────────────────────┐
                 │               Ingestion (once)             │
 CSV dataset ──► DataConverter ──► Embeddings ──► Astra DB     │
                 └────────────────────────────────────────────┘

 User ──► Flask (/get) ──► Retriever (Astra DB) ──► Prompt ──► Groq LLM ──► Answer
```

## 🧰 Tech Stack

| Area | Tools |
|------|-------|
| Language | Python |
| Web framework | Flask |
| LLM | `llama-3.3-70b-versatile` via Groq (`langchain-groq`) |
| Embeddings | `sentence-transformers/all-mpnet-base-v2` (HuggingFace) |
| Vector database | DataStax Astra DB (`langchain-astradb`) |
| RAG orchestration | LangChain |
| Data handling | Pandas |
| Containerisation | Docker |
| Orchestration | Kubernetes |
| Monitoring | Prometheus, Grafana |

## 📊 Dataset

`data/flipkart_product_review.csv` contains Flipkart products (for example, the boAt Rockerz 235v2 Bluetooth headset) along with their customer reviews.

| Column | Description | Used in project |
|--------|-------------|-----------------|
| `product_id` | Unique Flipkart product ID | No |
| `product_title` | Name of the product | Yes, stored as metadata (`product_name`) |
| `rating` | Customer rating (1 to 5) | No |
| `summary` | Short review headline (e.g. "Terrific purchase") | No |
| `review` | Full review text | Yes, embedded and searched |

Each review becomes one document in the Astra DB collection `flipkart_database`.

> Currently only `product_title` and `review` are ingested. Adding `rating` and `summary` to the document metadata would enable rating-based filtering and richer answers (see Future Improvements).

## 📁 Project Structure

```
FLIPKART_PRODUCT_RECOMMENDATION/
├── data/
│   └── flipkart_product_review.csv   # Product reviews dataset
├── flipkart/
│   ├── config.py                     # Environment variable / settings loader
│   ├── data_converter.py             # CSV → LangChain Documents
│   ├── data_ingestion.py             # Embeds documents and stores them in Astra DB
│   └── rag_chain.py                  # Retriever + prompt + LLM chain
├── utils/                            # Helper utilities
├── templates/                        # HTML templates (chat UI)
├── static/                           # CSS, JavaScript, images
├── prometheus/                       # Prometheus configuration
├── garfana/                          # Grafana configuration / dashboards
├── app.py                            # Flask app entry point
├── build_vectorstore.py              # One-time script to populate Astra DB
├── flask-deployment.yaml             # Kubernetes manifest
├── Dockerfile
├── requirements.txt
├── setup.py
└── .gitignore
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- A [Groq API key](https://console.groq.com/)
- An [Astra DB](https://astra.datastax.com/) database (API endpoint, application token, keyspace)
- A [HuggingFace token](https://huggingface.co/settings/tokens) (used for the embedding endpoint)
- Docker and kubectl (optional)

### 1. Clone the repository

```bash
git clone https://github.com/varundubey2804/FLIPKART_PRODUCT_RECOMMENDATION.git
cd FLIPKART_PRODUCT_RECOMMENDATION
```

### 2. Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
ASTRA_DB_API_ENDPOINT=your_astra_api_endpoint
ASTRA_DB_APPLICATION_TOKEN=your_astra_token
ASTRA_DB_KEYSPACE=your_keyspace
HUGGINGFACEHUB_API_TOKEN=your_huggingface_token
EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
```

> Variable names should match what `flipkart/config.py` reads. Never commit your `.env` file.

### 4. Build the vector store (run once)

```bash
python build_vectorstore.py
```

This reads the CSV, embeds every review and uploads it to Astra DB.

### 5. Run the app

```bash
python app.py
```

Open **http://127.0.0.1:5000** and start chatting.

## 🐳 Run with Docker

```bash
docker build -t flipkart-recommender .
docker run -p 5000:5000 --env-file .env flipkart-recommender
```

## ☸️ Deploy on Kubernetes

`flask-deployment.yaml` defines a `flask-app` Deployment (1 replica, image `flask-app:latest`, container port 5000) and a `flask-service` of type `LoadBalancer` that exposes it on port 80.

### 1. Build the image

```bash
docker build -t flask-app:latest .
```

If you use Minikube, build inside its Docker environment (`eval $(minikube docker-env)`) because the deployment uses `imagePullPolicy: IfNotPresent`.

### 2. Create the secret

The deployment reads all environment variables from a Kubernetes Secret named `llmops-secrets`:

```bash
kubectl create secret generic llmops-secrets \
  --from-literal=GROQ_API_KEY=your_groq_api_key \
  --from-literal=ASTRA_DB_API_ENDPOINT=your_astra_api_endpoint \
  --from-literal=ASTRA_DB_APPLICATION_TOKEN=your_astra_token \
  --from-literal=ASTRA_DB_KEYSPACE=your_keyspace \
  --from-literal=HUGGINGFACEHUB_API_TOKEN=your_huggingface_token \
  --from-literal=EMBEDDING_MODEL=sentence-transformers/all-mpnet-base-v2
```

### 3. Deploy

```bash
kubectl apply -f flask-deployment.yaml
kubectl get pods
kubectl get service flask-service
```

Once the `EXTERNAL-IP` of `flask-service` is assigned, open `http://<EXTERNAL-IP>` in your browser.

## 📈 Monitoring

Prometheus and Grafana run in a dedicated `monitoring` namespace on the cluster.

### 1. Create the namespace

```bash
kubectl create namespace monitoring
```

### 2. Deploy Prometheus and Grafana

```bash
kubectl apply -f prometheus/
kubectl apply -f garfana/
kubectl get pods -n monitoring
```

- **Prometheus** is configured through a ConfigMap (`prometheus-config`) with a 15s scrape interval. It scrapes itself and the Flask app's `/metrics` endpoint.
- **Grafana** runs with the default `grafana/grafana` image.

### 3. Access the services

| Service | Type | Port | URL |
|---------|------|------|-----|
| Flask app | LoadBalancer | 80 → 5000 | `http://<EXTERNAL-IP>` |
| Prometheus | NodePort | 32001 | `http://<NODE-IP>:32001` |
| Grafana | NodePort | 32000 | `http://<NODE-IP>:32000` |

On Minikube, get the URLs with `minikube service prometheus-service -n monitoring --url` (and `grafana-service` likewise).

### 4. Connect Grafana to Prometheus

1. Log in to Grafana (default credentials: `admin` / `admin`, you will be asked to change the password).
2. Go to **Connections → Data sources → Add data source → Prometheus**.
3. Set the URL to `http://prometheus-service.monitoring.svc.cluster.local:9090`.
4. Save and build dashboards on the metrics from the Flask app.

> Before deploying, update the Flask target in the `prometheus-config` ConfigMap (`34.42.228.136:5000`) to your own app's address.

## 💡 Example Queries

- "Which product has the best bass and battery life?"
- "Is this product good for daily use?"
- "What do customers say about the sound quality?"

## ⚠️ Notes

- The same embedding model must be used for ingestion and retrieval, otherwise search results will be poor. Make sure `EMBEDDING_MODEL` matches `sentence-transformers/all-mpnet-base-v2`, which `rag_chain.py` uses.
- The assistant answers only from retrieved reviews, so recommendations depend on what is in the dataset.

## 📸 Screenshots

_Add screenshots of the chat UI and the Grafana dashboard here._

## 🔮 Future Improvements

- Multi-turn chat memory
- Store `rating` and `summary` as metadata and filter or rank by rating
- Filters for price and brand
- Show product names and sources alongside answers
- CI/CD pipeline
- Alerting rules in Grafana

## 🤝 Contributing

1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Commit and push your changes
4. Open a Pull Request

## 📄 License

This project is licensed under the [MIT] License.

## 👤 Author

**Varun Dubey**
GitHub: [@varundubey2804](https://github.com/varundubey2804)
