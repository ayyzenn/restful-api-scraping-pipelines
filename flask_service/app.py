"""
Flask REST API - Microservice for data processing.
Demonstrates: Flask, CORS, REST design, integration with FastAPI backend.
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# FastAPI backend URL - for integration demo
FASTAPI_URL = "http://localhost:8000"


@app.route("/", methods=["GET"])
def root():
    """Welcome page with endpoint links."""
    return jsonify({
        "message": "Flask Data Processing Service",
        "health": "/health",
        "process_text": "POST /process/text",
        "proxy_products": "/proxy/products",
        "proxy_external_posts": "/proxy/external-posts",
    })


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "Flask"})


@app.route("/process/text", methods=["POST"])
def process_text():
    """
    Process text - simple transformation endpoint.
    Demonstrates request/response handling and data processing.
    """
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing 'text' in request body"}), 400

    text = data["text"]
    # Simple processing: word count, uppercase option
    words = text.split()
    result = {
        "original": text,
        "word_count": len(words),
        "char_count": len(text),
        "uppercase": data.get("uppercase", False) and text.upper() or text,
    }
    return jsonify(result)


@app.route("/proxy/products", methods=["GET"])
def proxy_products():
    """
    Proxy to FastAPI - fetches products from main backend.
    Demonstrates microservice integration and external API calls.
    """
    try:
        response = requests.get(f"{FASTAPI_URL}/products", timeout=5)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502


@app.route("/proxy/external-posts", methods=["GET"])
def proxy_external_posts():
    """Proxy to FastAPI's external posts endpoint."""
    try:
        limit = request.args.get("limit", 5, type=int)
        response = requests.get(f"{FASTAPI_URL}/external/posts?limit={limit}", timeout=5)
        response.raise_for_status()
        return jsonify(response.json())
    except requests.RequestException as e:
        return jsonify({"error": str(e)}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
