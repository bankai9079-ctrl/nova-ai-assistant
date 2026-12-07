const $ = (id) => document.getElementById(id);
const form = $("chatForm"), input = $("messageInput"), messagesEl = $("messages");
const welcome = $("welcome"), sendButton = $("sendButton");
let chats = JSON.parse(localStorage.getItem("nova_chats") || "[]");
let activeChatId = null;
let busy = false;

function saveChats(){ localStorage.setItem("nova_chats", JSON.stringify(chats)); renderHistory(); }
function currentChat(){
  let chat = chats.find(c => c.id === activeChatId);
  if(!chat){ chat = {id: crypto.randomUUID(), title:"New conversation", messages:[]}; chats.unshift(chat); activeChatId=chat.id; }
  return chat;
}
function renderHistory(){
  const list=$("historyList");
  if(!chats.length){list.innerHTML='<div class="empty-history">Your conversations will appear here.</div>';return;}
  list.innerHTML="";
  chats.slice(0,8).forEach(chat=>{
    const b=document.createElement("button"); b.className="history-item"; b.textContent=chat.title;
    b.title=chat.title; b.onclick=()=>loadChat(chat.id); list.appendChild(b);
  });
}
function addMessage(role, content, persist=true){
  const row=document.createElement("div"); row.className="message "+role;
  const avatar=document.createElement("div"); avatar.className="message-avatar"; avatar.textContent=role==="user"?"Y":"N";
  const body=document.createElement("div"); body.className="message-body";
  const name=document.createElement("div"); name.className="message-name"; name.textContent=role==="user"?"You":"NOVA";
  const bubble=document.createElement("div"); bubble.className="bubble"; bubble.textContent=content;
  body.append(name,bubble);
  if(role==="assistant"){
    const tools=document.createElement("div"); tools.className="message-tools";
    const copy=document.createElement("button"); copy.textContent="Copy response"; copy.onclick=()=>navigator.clipboard.writeText(content).then(()=>{copy.textContent="Copied";setTimeout(()=>copy.textContent="Copy response",1200)});
    tools.append(copy); body.append(tools);
  }
  row.append(avatar,body); messagesEl.appendChild(row);
  if(persist){const chat=currentChat();chat.messages.push({role,content});if(chat.title==="New conversation"&&role==="user")chat.title=content.slice(0,34)+(content.length>34?"…":"");saveChats();}
  messagesEl.scrollTop=messagesEl.scrollHeight;
}
function showWelcome(show){welcome.style.display=show?"block":"none";}
function loadChat(id){
  activeChatId=id;messagesEl.innerHTML="";const chat=currentChat();
  showWelcome(chat.messages.length===0);
  chat.messages.forEach(m=>addMessage(m.role,m.content,false));
  $("sidebar").classList.remove("open");
}
function newChat(){activeChatId=null;messagesEl.innerHTML="";showWelcome(true);input.focus();}
function typing(on){
  let el=$("typingIndicator");
  if(on&&!el){el=document.createElement("div");el.id="typingIndicator";el.className="message assistant";el.innerHTML='<div class="message-avatar">N</div><div class="message-body"><div class="message-name">NOVA</div><div class="bubble typing"><span></span><span></span><span></span></div></div>';messagesEl.appendChild(el);}
  if(!on&&el)el.remove();
  messagesEl.scrollTop=messagesEl.scrollHeight;
}
async function sendMessage(text){
  if(busy||!text.trim())return;
  busy=true;sendButton.disabled=true;showWelcome(false);
  const chat=currentChat();
  const previous=chat.messages.slice(-12);
  addMessage("user",text);
  input.value="";input.style.height="auto";typing(true);
  try{
    const response=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history:previous})});
    const data=await response.json();
    typing(false);
    if(!response.ok)throw new Error(data.error||"Something went wrong.");
    addMessage("assistant",data.reply);
  }catch(err){
    typing(false);
    addMessage("assistant","⚠ "+err.message,false);
  }finally{busy=false;sendButton.disabled=false;input.focus();}
}
form.addEventListener("submit",e=>{e.preventDefault();sendMessage(input.value);});
input.addEventListener("input",()=>{input.style.height="auto";input.style.height=Math.min(input.scrollHeight,130)+"px";});
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();form.requestSubmit();}});
$("newChat").onclick=newChat;
$("clearChat").onclick=()=>{if(!activeChatId)return;chats=chats.filter(c=>c.id!==activeChatId);saveChats();newChat();};
$("historyJump").onclick=()=>{if(chats.length)loadChat(chats[0].id);};
$("settingsButton").onclick=()=>$("setupModal").classList.add("show");
$("closeModal").onclick=$("doneModal").onclick=()=>$("setupModal").classList.remove("show");
$("mobileMenu").onclick=()=>$("sidebar").classList.toggle("open");
document.querySelectorAll(".suggestion").forEach(b=>b.onclick=()=>sendMessage(b.dataset.prompt));
async function checkStatus(){
  try{
    const r=await fetch("/api/status");const d=await r.json();
    $("statusDot").classList.toggle("online",d.configured);
    $("statusText").textContent=d.configured?"Gemini connected":"API key required";
    $("modelText").textContent=d.model;
    if(!d.configured)$("setupModal").classList.add("show");
  }catch{$("statusText").textContent="Server unavailable";}
}
renderHistory();checkStatus();
