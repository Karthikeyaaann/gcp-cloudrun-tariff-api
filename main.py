import os
import uuid
from datetime import datetime, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory audit log (or connect to Firestore in production)
SIMULATION_HISTORY = []


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "service": "TariffTwin Cloud Run API",
        "status": "online",
        "endpoint": "POST /simulate"
    }), 200


@app.route("/simulate", methods=["POST"])
def simulate_tariff():
    data = request.get_json(silent=True) or {}
    try:
        bcd_pct = float(data.get("bcd_pct", 15.0))
        cpo_usd = float(data.get("cpo_usd_per_mt", 920.0))
        usd_inr = float(data.get("usd_inr", 84.5))
        base_demand_mt = float(data.get("base_demand_mt", 742500.0))

        landed_inr_mt = round(cpo_usd * usd_inr * (1 + bcd_pct / 100.0), 2)
        retail_inr_kg = round((landed_inr_mt / 1000.0) * 1.17, 2)
        tariff_shift = (bcd_pct - 15.0) / 100.0
        projected_demand = max(250000, round(base_demand_mt * (1 - 0.52 * tariff_shift)))
        revenue_crores = round((projected_demand * cpo_usd * usd_inr * (bcd_pct / 100.0)) / 1e7, 2)

        record = {
            "simulation_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "bcd_pct": bcd_pct,
            "landed_inr_mt": landed_inr_mt,
            "retail_inr_kg": retail_inr_kg,
            "projected_demand_mt": projected_demand,
            "revenue_crores": revenue_crores,
        }
        SIMULATION_HISTORY.append(record)

        return jsonify({"status": "success", "simulation": record}), 200
    except (TypeError, ValueError) as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


@app.route("/history", methods=["GET"])
def get_history():
    return jsonify({"count": len(SIMULATION_HISTORY), "records": SIMULATION_HISTORY[-20:]}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
