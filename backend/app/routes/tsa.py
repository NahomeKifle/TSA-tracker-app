from flask import Blueprint, request, jsonify
from app.services.tsa_service import fetch_normalized_wait_times, TsaApiError

tsa_bp = Blueprint("tsa", __name__)

@tsa_bp.route("/api/tsa/wait", methods=["GET"])
def get_tsa_wait():
    airport = request.args.get("airport", "").strip()
    if not airport:
        return jsonify({"error": "airport query parameter is required"}), 400

    try:
        data = fetch_normalized_wait_times(airport)
        return jsonify(data), 200
    except TsaApiError as e:
        msg = str(e)
        status = 404 if "No mock data found" in msg else 500
        return jsonify({"airport": airport.upper(), "error": msg}), status
