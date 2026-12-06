import sys
sys.path.insert(0, "src")

import gradio as gr
from agent import tailor, decide


def get_draft(result):
    return result["__interrupt__"][0].value["action_requests"][0]["args"]["draft"]


def write(company, posting):
    result, config = tailor(posting, company)
    return get_draft(result), config


def approve(config):
    decide(config, True)
    return "Saved in the letters folder."


def reject(note, config):
    result = decide(config, False, note)
    return get_draft(result)


with gr.Blocks() as demo:
    company_box = gr.Textbox(label="Company")
    posting_box = gr.Textbox(label="Job posting", lines=10)
    write_btn = gr.Button("Write letter")
    draft_box = gr.Textbox(label="Draft", lines=15)
    note_box = gr.Textbox(label="If you reject: what should change?")
    approve_btn = gr.Button("Approve and save")
    reject_btn = gr.Button("Reject and revise")
    message_box = gr.Markdown()
    config_state = gr.State()

    write_btn.click(write, [company_box, posting_box], [draft_box, config_state])
    approve_btn.click(approve, config_state, message_box)
    reject_btn.click(reject, [note_box, config_state], draft_box)

demo.launch(share=True)
