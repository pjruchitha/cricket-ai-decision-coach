from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import math

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class MatchInput(BaseModel):
    overs_left: int
    wickets_left: int
    required_run_rate: float
    pitch: str
    bowler_type: str
    batsman_type: str

# Simple graph: relationships
strategy_graph = {
    "slow_spinner": "rotate strike",
    "flat_pacer": "attack",
    "low_wickets": "preserve wickets",
    "high_rrr": "send aggressive batsman"
}

# Past match vectors
past_matches = [
    {"vector": [5, 3, 12], "decision": "send aggressive batsman"},
    {"vector": [10, 7, 7], "decision": "play balanced"},
    {"vector": [4, 2, 9], "decision": "preserve wickets"},
]

def similarity(v1, v2):
    return sum(a*b for a, b in zip(v1, v2)) / (
        math.sqrt(sum(a*a for a in v1)) * math.sqrt(sum(b*b for b in v2))
    )

def ml_win_probability(data):
    score = 50

    if data.required_run_rate > 10:
        score -= 20
    else:
        score += 10

    if data.wickets_left <= 3:
        score -= 15
    else:
        score += 10

    if data.overs_left <= 5:
        score -= 10

    return max(5, min(score, 95))

def vector_search(data):
    current = [data.overs_left, data.wickets_left, data.required_run_rate]
    best = max(past_matches, key=lambda x: similarity(current, x["vector"]))
    return best["decision"]

def graph_decision(data):
    if data.wickets_left <= 3:
        return strategy_graph["low_wickets"]

    if data.required_run_rate > 10:
        return strategy_graph["high_rrr"]

    key = f"{data.pitch.lower()}_{data.bowler_type.lower()}"
    return strategy_graph.get(key, "play balanced")

def generate_explanation(data, decision, win_prob):
    return (
        f"The system recommends '{decision}' because overs left are {data.overs_left}, "
        f"wickets left are {data.wickets_left}, required run rate is {data.required_run_rate}, "
        f"pitch is {data.pitch}, and bowler type is {data.bowler_type}. "
        f"Estimated win probability is {win_prob}%."
    )

@app.post("/decision")
def decision_agent(data: MatchInput):
    # LangGraph-style flow:
    # input → ML prediction → vector search → graph reasoning → final decision

    win_prob = ml_win_probability(data)
    similar_decision = vector_search(data)
    graph_action = graph_decision(data)

    final_decision = graph_action

    explanation = generate_explanation(data, final_decision, win_prob)

    return {
        "win_probability": win_prob,
        "similar_past_match_decision": similar_decision,
        "graph_based_strategy": graph_action,
        "final_decision": final_decision,
        "explanation": explanation
    }

@app.post("/upload-scorecard")
async def upload_scorecard(file: UploadFile = File(...)):
    df = pd.read_csv(file.file)

    avg_runs = df["runs"].mean()
    avg_wickets = df["wickets"].mean()

    return {
        "average_runs": round(avg_runs, 2),
        "average_wickets": round(avg_wickets, 2),
        "insight": "Scorecard analyzed successfully. This works like a simple code-interpreter feature."
    }