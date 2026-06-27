from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------- STATE ----------------
state = {
    "started": False,
    "score": 0,
    "step": 0,
    "history": []
}

TOTAL_QUESTIONS = 5

# ---------------- SMART QUESTION ENGINE ----------------
def generate_question(answer):

    answer = answer.lower()

    if state["step"] == 0:
        return "Tell me about yourself"

    if "project" in answer:
        return "Can you explain your project in technical depth?"
    elif "ml" in answer or "ai" in answer:
        return "What model or technique did you use and why?"
    elif "overfitting" in answer:
        return "How do you prevent overfitting in machine learning?"
    elif "challenge" in answer:
        return "What was the biggest challenge you faced?"
    else:
        return "Can you elaborate with a real example?"


# ---------------- SCORING SYSTEM ----------------
def evaluate_answer(text):

    text = text.lower()
    score = 0

    if len(text) > 80:
        score += 2
    elif len(text) > 40:
        score += 1

    keywords = ["project", "ai", "ml", "model", "solution",
                "experience", "challenge", "learning"]

    for k in keywords:
        if k in text:
            score += 1

    return score


# ---------------- CORE LOGIC ----------------
def process(text):

    text = text.strip()

    # START
    if text.lower() == "start":
        state["started"] = True
        state["score"] = 0
        state["step"] = 0
        state["history"] = []
        return "Tell me about yourself"

    if not state["started"]:
        return "Click Start Interview first"

    # evaluate answer
    state["score"] += evaluate_answer(text)
    state["history"].append(text)

    state["step"] += 1

    # END CONDITION
    if state["step"] >= TOTAL_QUESTIONS:
        return "END"

    # next question
    return generate_question(text)


# ---------------- API ----------------
@app.route("/test", methods=["POST"])
def test():

    text = request.json.get("text", "")
    reply = process(text)

    if reply == "END":

        max_score = TOTAL_QUESTIONS * 4
        percent = round((state["score"] / max_score) * 100, 2)

        if percent >= 80:
            feedback = "Excellent Performance 🚀 Ready for interviews"
        elif percent >= 50:
            feedback = "Good Performance 👍 Keep improving"
        else:
            feedback = "Needs Improvement 📘 Practice more"

        return jsonify({
            "status": "completed",
            "score": state["score"],
            "total": max_score,
            "percentage": percent,
            "feedback": feedback
        })

    return jsonify({
        "reply": reply,
        "progress": state["step"],
        "total": TOTAL_QUESTIONS
    })


# ---------------- FRONTEND ----------------
@app.route("/")
def home():
    return render_template_string("""

<!DOCTYPE html>
<html>
<head>
<title>AI Smart Interviewer</title>

<style>
body {
  font-family: Arial;
  background: linear-gradient(120deg,#e3f2fd,#f3e5f5);
}

.container {
  width: 65%;
  margin: auto;
  background: white;
  padding: 20px;
  margin-top: 20px;
  border-radius: 12px;
}

#chat {
  height: 350px;
  overflow-y: auto;
  border: 1px solid #ddd;
  padding: 10px;
  background: #fafafa;
}

.user { text-align:right; color:blue; margin:5px; }
.ai { text-align:left; color:green; margin:5px; }

.progress {
  height: 10px;
  background: #ddd;
  border-radius: 5px;
  overflow: hidden;
}

.bar {
  height: 100%;
  width: 0%;
  background: green;
}

.status {
  margin: 10px 0;
  padding: 10px;
  background: #fff3cd;
  border-radius: 6px;
}

button {
  padding: 10px;
  margin: 5px;
  border: none;
  border-radius: 6px;
  font-weight: bold;
  cursor: pointer;
}

.start { background: green; color: white; }
.mic { background: purple; color: white; }
.stop { background: red; color: white; }
.send { background: blue; color: white; }

input {
  width: 60%;
  padding: 10px;
}

#scoreCard{
  display:none;
  margin-top:15px;
  padding:15px;
  text-align:center;
  background:#e8f5e9;
  border-radius:10px;
}
</style>
</head>

<body>

<div class="container">

<h2>🤖 AI Smart Interviewer (FINAL)</h2>

<div id="progressText">Question 0 / 5</div>

<div class="progress">
  <div class="bar" id="bar"></div>
</div>

<div id="chat"></div>

<div class="status" id="status">Idle</div>

<!-- SCORE CARD -->
<div id="scoreCard">
  <h2>🎯 Interview Completed</h2>
  <h3 id="finalScore"></h3>
  <h3 id="finalPercent"></h3>
  <p id="finalFeedback"></p>
  <button onclick="restart()" style="background:green;color:white;padding:10px;border:none;border-radius:6px;">
    Restart Interview
  </button>
</div>

<input id="text" placeholder="Type or speak answer..." />
<button class="send" onclick="send()">Send</button>

<br>

<button class="start" onclick="startInterview()">Start Interview</button>
<button class="mic" onclick="startMic()">🎤 Start Mic</button>
<button class="stop" onclick="stopMic()">⏹ Stop Mic</button>

</div>

<script>

let recognition;

// ---------------- UI ----------------
function add(t,c){
  let d=document.createElement("div");
  d.className=c;
  d.innerText=t;
  document.getElementById("chat").appendChild(d);
}

// ---------------- SPEAK ----------------
function speak(t){
  let u=new SpeechSynthesisUtterance(t);
  speechSynthesis.speak(u);
}

// ---------------- START ----------------
function startInterview(){
  fetch("/test",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({text:"start"})
  })
  .then(r=>r.json())
  .then(d=>{
    add("AI: "+d.reply,"ai");
    speak(d.reply);
  });
}

// ---------------- SEND ----------------
function send(){
  let t=document.getElementById("text").value;
  if(!t) return;

  add("You: "+t,"user");
  document.getElementById("text").value="";
  processAnswer(t);
}

// ---------------- PROCESS ----------------
function processAnswer(text){

  fetch("/test",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({text})
  })
  .then(r=>r.json())
  .then(d=>{

    if(d.status=="completed"){

      document.getElementById("scoreCard").style.display="block";

      document.getElementById("finalScore").innerText=
        "Score: "+d.score+" / "+d.total;

      document.getElementById("finalPercent").innerText=
        "Percentage: "+d.percentage+"%";

      document.getElementById("finalFeedback").innerText=
        d.feedback;

      add("AI: Interview Completed 🎯","ai");
      speak("Interview completed. You scored "+d.percentage+" percent");

      return;
    }

    add("AI: "+d.reply,"ai");
    speak(d.reply);

    document.getElementById("progressText").innerText =
      "Question "+d.progress+" / "+d.total;

    let p=(d.progress/d.total)*100;
    document.getElementById("bar").style.width=p+"%";
  });
}

// ---------------- MIC ----------------
function startMic(){

  if(!('webkitSpeechRecognition' in window)){
    alert("Use Chrome");
    return;
  }

  recognition=new webkitSpeechRecognition();
  recognition.lang="en-US";
  recognition.continuous=false;

  recognition.start();

  recognition.onresult=function(e){
    let text=e.results[0][0].transcript;
    add("You (voice): "+text,"user");
    processAnswer(text);
  };
}

// ---------------- STOP MIC ----------------
function stopMic(){
  if(recognition){
    recognition.stop();
  }
}

// ---------------- RESTART ----------------
function restart(){
  location.reload();
}

</script>

</body>
</html>

""")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)