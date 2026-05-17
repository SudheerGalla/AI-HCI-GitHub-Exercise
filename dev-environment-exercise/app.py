import gradio as gr

def hello_world(name):
    return f"Hello, {name}! Welcome to my AI/HCI development environment project."

demo = gr.Interface(
    fn=hello_world,
    inputs=gr.Textbox(label="Sudheer Galla's Gradio bot."),
    outputs=gr.Textbox(label="Output"),
    title="Hello World Development Environment App",
    description="This simple Gradio application confirms that the local development environment is working."
)

if __name__ == "__main__":
    demo.launch()