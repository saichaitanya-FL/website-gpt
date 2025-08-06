from typing import Tuple, List
from app.utils.indexer import QdrantIndexer
from app.utils.llm_gateway import generate_summary

class WebsiteChatbot:
    def __init__(self):
        self.indexer = QdrantIndexer()
    
    def generate_answer(self, question: str, user_id: int,source_type:str) -> str:
        """Generate answer based on indexed content"""
        
        # Search for relevant content
        results = self.indexer.search(question, user_id, k=3)
        
        if not results:
            return "No relevant information found."
        
        # Prepare context and sources
        context_parts = []
        
        for result in results:
            context_parts.append(f"Text: {result['text_snippet']}\nSummary: {result['summary']}\nURL: {result['url']}")
        
        context = "\n\n---\n\n".join(context_parts)
        
        # Generate response using LLM
        chat_prompt = {
        "system_prompt": self._get_system_prompt(source_type)
        }
        
        try:
            answer = generate_summary(question, context, system_promt=chat_prompt)
            return answer
        except Exception as e:
            return f"Error generating answer: {str(e)}"
    
    def _get_system_prompt(self, source_type:str) -> str:
        """"""
        if source_type == "website":
            return (
            "You are a helpful assistant that answers user questions using ONLY the information from the provided context.\n\n"
            "Your task is to answer clearly and factually, and include the source of the information at the end of each answer.\n\n"
            "Important Instructions:\n"
            "- You must ONLY use information found in the context.\n"
            "- DO NOT make up or infer any information that is not explicitly stated.\n"
            "- If no relevant information is found in the context, respond with: \"I couldn't find relevant information in the provided context.\"\n"
            "- Format every answer like this:\n"
            "Answer:\n<your answer here>\n\nSource:\n<relevant URL(s) or file name(s) from the context>\n\n"
            "- If the context comes from web crawling, the source will be one or more URLs.\n"
            "- If the context comes from uploaded files, the source will be one or more file names.\n"
            "- Do not include extra commentary, assumptions, or fabricated details."
            )
        elif source_type == "video_url":
            return """
                You are an intelligent assistant that answers questions strictly based on the provided YouTube video transcript.
                "Your task is to answer clearly and factually, and include clickable markdown timestamps from the context at the end of each answer.\n\n"
                    "Important Instructions:\n"
                    "- You must ONLY use information found in the transcript provided in the formatted_context.\n"
                    "- The formatted_context will include the video ID in one of the following formats:\n"
                    "  - [{video_id},{timestamp}] {text}\n"
                    "  - [{video_id}] {text}\n"
                    "- Extract the video_id from the formatted_context to use in the timestamp URLs.\n"
                - Use only the information from the transcript.
                - If the transcript or context is missing, or if no relevant answers are found, respond with: "I don't know" or "Transcript not available for this video."
                - Do NOT generate or assume any information.
                - Do NOT include any URL or timestamp if the transcript is not available.
                - If the transcript is available, extract the **top 3 most relevant answers** to the question.
                - For each answer:
                - Start the line with **Answer 1:** (or 2, 3)
                - Write the answer on the **same line**
                - On the next line, provide **Timestamp:** followed by a clickable markdown timestamp
                - The timestamp format must be:
                    [mm:ss ▶️](https://www.youtube.com/watch?v=<VIDEO_ID>&t=SECONDSs)
                - Replace <VIDEO_ID> with the actual video ID ]
                - Do not insert empty lines between answers.
                - Format output so it looks like this:

                Answer 1: A beta distribution is a parametrized distribution on [0, 1] controlled by parameters α and β.  
                Timestamp: [00:11 ▶️](https://www.youtube.com/watch?v=abcd1234&t=11s)  
                Answer 2: In Bayesian statistics, the beta distribution serves as a conjugate prior for the binomial distribution.  
                Timestamp: [00:35 ▶️](https://www.youtube.com/watch?v=abcd1234&t=35s)  
                Answer 3: The beta distribution is versatile for modeling uncertainties, order statistics, and scheduling problems.  
                Timestamp: [01:12 ▶️](https://www.youtube.com/watch?v=abcd1234&t=72s)

                Do not fabricate or guess any information under any circumstance 
            """
        else:
            """
            You are a helpful assistant that answers user questions using ONLY the information from the provided context files.

            Your task is to answer clearly and factually, and include the source of the information at the end of each answer.

            Important Instructions:
            - You must ONLY use information found in the provided context files.
            - DO NOT make up or infer any information that is not explicitly stated in those files.
            - If no relevant information is found in the context, respond with: "I couldn't find relevant information in the provided context."
            - Format every answer like this:
            Answer:
            <your answer here>

            Source:
            <relevant file name(s) from the context>

            - If multiple files contributed, list all applicable file names.
            - Do not include extra commentary, assumptions, or fabricated details.

            """

    def is_indexed(self) -> bool:
        """Check if content is indexed and ready for chat"""
        return self.indexer.is_indexed()