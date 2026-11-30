import os
import socket
import redis
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "redis-service")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
APP_VERSION = os.getenv("APP_VERSION", "v1.0")
GITOPS_TOOL = os.getenv("GITOPS_TOOL", "ArgoCD Synced")
ELECTION_TITLE = os.getenv("ELECTION_TITLE", "PakPoll - Live Election 2026")
CONSTITUENCY = os.getenv("CONSTITUENCY", "National Assembly Constituencies (NA-250)")

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

PARTIES = {
    "PTI": {"name": "Candidate A (PTI)", "symbol": "🏏", "color": "#01411C"},
    "PMLN": {"name": "Candidate B (PML-N)", "symbol": "🦁", "color": "#D97706"},
    "PPP": {"name": "Candidate C (PPP)", "symbol": "🏹", "color": "#DC2626"},
    "MQMP": {"name": "Candidate D (MQM-P)", "symbol": "🪁", "color": "#16A34A"},
    "JI": {"name": "Candidate E (JI)", "symbol": "⚖️", "color": "#2563EB"},
}

def init_votes():
    for key in PARTIES:
        if not r.exists(f"votes:{key}"):
            r.set(f"votes:{key}", 0)

@app.route("/")
def index():
    init_votes()
    return render_template(
        "index.html",
        title=ELECTION_TITLE,
        constituency=CONSTITUENCY,
        version=APP_VERSION,
        gitops_tool=GITOPS_TOOL,
        pod_name=socket.gethostname(),
        parties=PARTIES
    )

@app.route("/api/vote", methods=["POST"])
def vote():
    data = request.get_json()
    party = data.get("party")
    if party in PARTIES:
        r.incr(f"votes:{party}")
        return jsonify({"status": "success", "party": party})
    return jsonify({"status": "error", "message": "Invalid party"}), 400

@app.route("/api/results", methods=["GET"])
def results():
    init_votes()
    counts = {k: int(r.get(f"votes:{k}") or 0) for k in PARTIES}
    total = sum(counts.values())
    return jsonify({"counts": counts, "total": total, "pod": socket.gethostname()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
