from app import create_app
from app.routes.tsa import tsa_bp

app = create_app()
app.register_blueprint(tsa_bp)

@app.route("/health", methods=["GET"])
def health_check():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(debug=True)