"""Local demo: python app.py, then open the address it prints. Needs Ollama with qwen3.5:4b."""

import gradio as gr

from src.assistant import new_state, ollama_extract, ollama_suggest, step

EXAMPLES = [
    "Hazme un cronograma para cambiar las computadoras de la oficina en 2 meses",
    "Tengo que pintar el departamento, contratar el flete y mudarme. Pintar son 3 días, entre 2 y 6.",
]


def reply(message, history, state):
    if not message.strip():
        return "", history, state
    history = history + [{"role": "user", "content": message}]
    try:
        state, answer = step(state, message, ollama_extract, ollama_suggest)
    except OSError:
        answer = "No hay conexión con el modelo. Hay que abrir Ollama y volver a enviar el mensaje."
    return "", history + [{"role": "assistant", "content": answer}], state


with gr.Blocks(title="Plan y riesgo") as demo:
    gr.Markdown("# ¿Llego a tiempo?\nCuenta tu proyecto como te salga. Te pregunto lo que falte y calculo la probabilidad de cumplir el plazo.")
    state = gr.State(new_state)
    chat = gr.Chatbot(height=480, label="Conversación")
    box = gr.Textbox(label="Tu mensaje", placeholder="Qué hay que hacer, cuánto tarda y para cuándo", lines=2)
    with gr.Row():
        send = gr.Button("Enviar", variant="primary")
        clear = gr.Button("Empezar de nuevo")
    gr.Examples(EXAMPLES, box, label="Ejemplos")
    for event in (box.submit, send.click):
        event(reply, [box, chat, state], [box, chat, state])
    clear.click(lambda: ("", [], new_state()), None, [box, chat, state])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1")
