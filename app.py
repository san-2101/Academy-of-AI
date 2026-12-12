from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return jsonify(message="Hello from Flask CI/CD demo!")


@app.route("/health")
def health():
    """Liveness check: confirms the app process is alive."""
    return jsonify(status="ok"), 200


@app.route("/ready")
def ready():
    """Readiness check: add dependency checks (database, cache) here."""
    return jsonify(status="ready"), 200


@app.route("/add/<int:a>/<int:b>")
def add(a, b):
    return jsonify(result=a + b)


if __name__ == "__main__":
    # Local development only. In Docker, gunicorn runs the app.
    app.run(host="0.0.0.0", port=5000, debug=False)
