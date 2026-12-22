const $ = (id) => document.querySelector(id), form = $("form"), text = $("#text"), log = $("#log"), state = $("#state");
let name = "", me = "", link = null, wait = 500;

function show(event) {
  if (event.here) $("#here").textContent = "Here: " + event.here.join(", ");
  if (event.kind === "you") { me = event.who; state.textContent = `You are ${me}`; log.replaceChildren(); return; }     // the past comes again after a reconnect
  const line = document.createElement("li"), when = document.createElement("time");
  when.textContent = new Date(event.at * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  if (event.kind === "say") {
    const who = document.createElement("strong");
    who.textContent = event.who + " ";
    line.append(who, event.text, when);                       // append(text) never turns text into elements
  } else {
    line.className = "event";
    line.append(event.who + (event.kind === "join" ? " came in" : " left"), when);
  }
  const atEnd = log.scrollHeight - log.scrollTop - log.clientHeight < 60;
  log.append(line);
  if (atEnd || event.who === me) log.scrollTop = log.scrollHeight;     // do not tear anybody away who is reading further up
}

function connect() {
  link = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/chat");
  link.onopen = () => { wait = 500; link.send(JSON.stringify({ name })); };
  link.onmessage = (message) => show(JSON.parse(message.data));
  link.onclose = () => {
    state.textContent = "Connection lost. Trying again …";
    setTimeout(connect, wait * (0.5 + Math.random()));        // longer every time, and not all at the same moment
    wait = Math.min(wait * 2, 15000);
  };
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const typed = text.value.trim();
  if (!typed) return;
  if (!name) {
    name = typed;
    text.placeholder = "Message";
    text.setAttribute("aria-label", "Message");
    form.querySelector("button").textContent = "Send";
    connect();
  } else if (link.readyState === WebSocket.OPEN) link.send(JSON.stringify({ say: typed }));
  else return;                                                // keep the text until the connection is back
  text.value = "";
});
