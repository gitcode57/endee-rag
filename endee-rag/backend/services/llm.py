import os
import logging
import openai

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, api_key=None, model="gpt-3.5-turbo"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        if self.api_key:
            self.client = openai.OpenAI(api_key=self.api_key)
        else:
            self.client = None
            logger.warning("No OpenAI API key found, running in MOCK mode.")

    def answer_question(self, question, context):
        if not self.client:
            return f"[MOCK ANSWER] Based on the context: '{context[:100]}...', the answer is likely relative to {question}."

        prompt = f"""
        You are a helpful assistant for the Endee vector database.
        Use the following context to answer the user's question.
        If the answer is not in the context, say that you don't know, but try to be as helpful as possible.

        Context:
        {context}

        Question: {question}
        Answer:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content
