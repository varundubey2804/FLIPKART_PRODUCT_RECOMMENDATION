# app.py

from flask import Flask, render_template, request
from flipkart.rag_chain import RAGChainBuilder
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__)

    # Load GROQ API KEY
    groq_api_key = os.getenv("GROQ_API_KEY")

    # Initialize RAG
    rag_builder = RAGChainBuilder(api_key=groq_api_key)

    # LOAD ASTRA DB (no local path)
    rag_builder.load_vector_db()

    # Build chain
    rag_chain = rag_builder.build_chain()

    # Home page
    @app.route("/")
    def index():
        return render_template("index.html")

    # Route for AJAX POST requests from frontend
    @app.route("/get", methods=["POST"])
    def get_bot_response():
        user_msg = request.form.get("msg")  # matches your JS AJAX data
        if user_msg:
            response = rag_chain.invoke(user_msg)
            bot_reply = response.content
        else:
            bot_reply = "Sorry, I didn't get that."
        return bot_reply

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
