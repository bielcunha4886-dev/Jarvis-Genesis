import os
import pathlib
import threading
import gradio as gr
from core import Memory, stream

BASE = pathlib.Path(__file__).parent
PROMPT = (BASE / "personality.txt").read_text(encoding="utf-8")
MODEL = os.getenv("GENESIS_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
lock = threading.Lock()
engine = None

def get_engine():
    global engine
    if engine is None:
        from transformers import pipeline
        engine = pipeline("text-generation", model=MODEL, device=-1)
    return engine

def reply(message, history):
    if not message.strip():
        return ""
    messages = [{"role": "system", "content": PROMPT}]
    messages.extend({"role": m["role"], "content": m["content"]} for m in history[-8:] if isinstance(m.get("content"), str) and m["role"] in ("user", "assistant"))
    messages.append({"role": "user", "content": message})
    with lock:
        result = get_engine()(messages, max_new_tokens=384, do_sample=True, temperature=0.6)
    return result[0]["generated_text"][-1]["content"]

css = """
.gradio-container {background:#081820!important;color:#ccebf1!important;}
#hud {text-align:center;color:#54dce9;padding:24px;letter-spacing:4px;}
#reactor {width:145px;height:145px;border:5px double #54dce9;border-radius:50%;margin:auto;display:grid;place-items:center;box-shadow:0 0 25px #246b89,inset 0 0 20px #246b89;}
"""
with gr.Blocks(css=css, title="J.A.R.V.I.S. Genesis") as demo:
    gr.HTML('<div id="hud"><div id="reactor">J.A.R.V.I.S.</div><h2>GENESIS WEB</h2>NEXORIUM INDUSTRIES</div>')
    gr.Markdown("Motor Qwen real · CPU · O primeiro carregamento pode demorar. Histórico desta sessão apenas.")
    gr.ChatInterface(fn=reply, type="messages", chatbot=gr.Chatbot(type="messages", height=420), textbox=gr.Textbox(placeholder="Como posso auxiliá-lo, Senhor?"))
if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(server_name="0.0.0.0", server_port=int(os.getenv("PORT", "7860")), share=False)
