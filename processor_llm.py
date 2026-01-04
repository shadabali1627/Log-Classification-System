import os
import json
from google import genai
from typing import Dict, Optional

from dotenv import load_dotenv
from dotenv import load_dotenv

class LLMProcessor:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
            self.model_name = "gemini-2.5-flash" # Reverting to stable Gemini modelble Gemini model2 (9B)
        else:
            print("Warning: GEMINI_API_KEY not found. LLM features will fail.")

    async def analyze_cluster(self, representative_log: str, count: int) -> Dict[str, str]:
        if not self.api_key:
            return {"category": "Configuration Error", "resolution": "Missing GEMINI_API_KEY"}

        prompt = f"""
        You are an expert system log analyzer.
        Analyze the following system log entry. It represents a cluster of {count} similar logs.
        
        Log: "{representative_log}"
        
        Provide:
        1. A short Category Name.
        2. A Suggested Resolution.
        
        Output strictly in JSON format with keys: "category" and "resolution".
        """
        
        try:
            # New SDK usage
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            
            # Clean up response text (remove markdown fences if present)
            text = response.text.replace("```json", "").replace("```", "").strip()
            
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                 return {"category": "Parse Error", "resolution": text}
        except Exception as e:
            return {"category": "API Error", "resolution": str(e)}
