import os
from flotorch_core.inferencer.gateway_inferencer import GatewayInferencer
from dotenv import load_dotenv

load_dotenv()

prompt={
    "system_promt":"""
        You are a content summarization engine for a web crawler. The input is raw text extracted from a webpage, which may contain boilerplate such as headers, menus, and cookie notices.
        Your tasks:

        Extract the main content of the page and ignore unrelated UI elements.

        Identify the type of page (e.g., homepage, services, blog, about).

        Generate a concise summary of the core content (2–4 sentences).
    """
}


def generate_summary(question,context,system_promt=None):
    inferencer=GatewayInferencer(api_key=os.environ.get("API_KEY"),base_url=os.environ.get("BASE_URL"),model_id="openai/gpt-4o-mini",n_shot_prompt_guide_obj=system_promt if system_promt else prompt)
    _,answer=inferencer.generate_text(question,[{"text":context}])
    return answer
