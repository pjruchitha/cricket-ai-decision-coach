import { useState } from "react";

function App() {
  const [form, setForm] = useState({
    overs_left: "",
    wickets_left: "",
    required_run_rate: "",
    pitch: "",
    bowler_type: "",
    batsman_type: ""
  });

  const [result, setResult] = useState(null);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const getDecision = async () => {
    const res = await fetch("http://127.0.0.1:8000/decision", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        overs_left: Number(form.overs_left),
        wickets_left: Number(form.wickets_left),
        required_run_rate: Number(form.required_run_rate),
        pitch: form.pitch,
        bowler_type: form.bowler_type,
        batsman_type: form.batsman_type
      })
    });

    const data = await res.json();
    setResult(data);
  };

  return (
    <div style={{ padding: "30px", fontFamily: "Arial" }}>
      <h2>🏏 Cricket Decision Intelligence Coach</h2>

      <input name="overs_left" placeholder="Overs left" onChange={handleChange} />
      <br /><br />

      <input name="wickets_left" placeholder="Wickets left" onChange={handleChange} />
      <br /><br />

      <input name="required_run_rate" placeholder="Required run rate" onChange={handleChange} />
      <br /><br />

      <input name="pitch" placeholder="Pitch: slow / flat" onChange={handleChange} />
      <br /><br />

      <input name="bowler_type" placeholder="Bowler: spinner / pacer" onChange={handleChange} />
      <br /><br />

      <input name="batsman_type" placeholder="Batsman: aggressive / anchor" onChange={handleChange} />
      <br /><br />

      <button onClick={getDecision}>Get AI Decision</button>

      {result && (
        <div style={{ marginTop: "25px" }}>
          <h3>Win Probability: {result.win_probability}%</h3>
          <p><b>Similar Past Match:</b> {result.similar_past_match_decision}</p>
          <p><b>Graph Strategy:</b> {result.graph_based_strategy}</p>
          <h3>Final Decision: {result.final_decision}</h3>
          <p><b>Why:</b> {result.explanation}</p>
        </div>
      )}
    </div>
  );
}

export default App;