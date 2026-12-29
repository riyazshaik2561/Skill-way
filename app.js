import { ConversationAgent, BrowserAudioInterface, InteractionType }
  from "@sarvam/voice-agents-sdk/browser";

const $ = (id) => document.getElementById(id);
const token = new URLSearchParams(location.hash.slice(1)).get("token") || "";
history.replaceState(null, "", location.pathname);
const auth = { Authorization: `Bearer ${token}` };
let me, agent;

function idle(message) {
  agent = null;
  $("talk").textContent = "Start talking";
  $("talk").disabled = false;
  $("status").textContent = message;
}

function line(msg) {
  const p = document.createElement("p");
  p.textContent = `${msg.role === "user" ? "You" : "Coach"}: ${msg.content}`;
  $("log").append(p);
  p.scrollIntoView();
}

window.stopCall = async () => {
  const current = agent;
  if (!current) return;
  idle("Call ended");
  await current.stop();
};

async function start() {
  $("talk").disabled = true;
  $("status").textContent = "Connecting…";
  try {
    const current = new ConversationAgent({
      apiKey: "",
      baseUrl: `${location.origin}/api/sarvam/`,
      customHeaders: auth,
      config: {
        ...me.config,
        user_identifier_type: "custom",
        interaction_type: InteractionType.CALL,
        input_sample_rate: 16000,
        output_sample_rate: 16000,
        agent_variables: me.agent_variables,
      },
      audioInterface: new BrowserAudioInterface(16000),
      transcriptCallback: async (m) => line(m),
      endCallback: async () => { if (agent === current) idle("Call ended"); },
    });
    agent = current;
    await current.start();
    if (!(await current.waitForConnect(10))) throw new Error("timed out");
    $("talk").textContent = "End call";
    $("talk").disabled = false;
    $("status").textContent = "Listening";
  } catch (e) {
    console.error(e);
    await window.stopCall();
    idle("Could not connect. Check your internet and microphone, then try again.");
  }
}

$("talk").onclick = () => (agent ? window.stopCall() : start());

fetch("/api/me", { headers: auth })
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then((data) => {
    me = data;
    for (const step of me.roadmap) {
      const li = document.createElement("li");
      li.textContent = step.title;
      if (step.done) li.className = "done";
      $("roadmap").append(li);
    }
    idle(`Hi ${me.name}`);
  })
  .catch(() => { $("status").textContent = "Could not load your profile. Sign in again."; });
