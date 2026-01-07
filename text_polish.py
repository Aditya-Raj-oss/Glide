# text_polish.py
import re
from config import get_config

try:
    # Anthropic client is optional; used only if provider = "anthropic"
    from anthropic import Anthropic
except ImportError:  # pragma: no cover - handled gracefully at runtime
    Anthropic = None

class TextPolisher:
    def __init__(self, use_llm=False, api_key=None):
        self.use_llm = use_llm
        self.api_key = api_key

        # Read provider config
        self.provider = get_config("llm_provider", "ollama")
        self.model_name = get_config("llm_model", "phi3:mini")
        self.endpoint = get_config("llm_endpoint", "http://localhost:1234/v1/chat/completions")

        self.client = None
        if self.use_llm and self.provider == "anthropic" and api_key and Anthropic is not None:
            self.client = Anthropic(api_key=api_key)
    
    def polish(self, raw_text):
        """Main polishing method - uses LLM if available, else regex."""
        if not raw_text:
            return ""

        if self.use_llm and self.provider != "none":
            cleaned = self.polish_with_llm(raw_text)
            if cleaned:
                return cleaned

        # Fallback: regex-only cleanup
        return self.polish_with_regex(raw_text)

    def polish_long(self, raw_text, max_chunk_chars: int = 800) -> str:
        """Polish long text by splitting into chunks and polishing each.

        This avoids hitting provider output limits by never sending extremely
        long text to the LLM in a single call. For short inputs it behaves
        exactly like `polish`.
        """
        text = (raw_text or "").strip()
        if not text:
            return ""

        if len(text) <= max_chunk_chars:
            return self.polish(text)

        chunks = []
        n = len(text)
        start = 0

        while start < n:
            end = min(start + max_chunk_chars, n)

            # Prefer to break at sentence boundaries near the end of the chunk
            break_pos = -1
            sentence_seps = [". ", "! ", "? ", "\n"]
            for sep in sentence_seps:
                pos = text.rfind(sep, start, end)
                if pos != -1 and pos > break_pos:
                    break_pos = pos + len(sep) - 1  # include punctuation

            # If no good sentence boundary, fall back to last space
            if break_pos == -1 or break_pos <= start + max_chunk_chars * 0.3:
                space_pos = text.rfind(" ", start, end)
                if space_pos != -1 and space_pos > start:
                    break_pos = space_pos
                else:
                    break_pos = end

            chunk = text[start:break_pos].strip()
            if chunk:
                chunks.append(self.polish(chunk))

            start = break_pos

        return " ".join(chunks).strip()
    
    def polish_with_llm(self, raw_text):
        """Use configured LLM (Ollama / LM Studio / Anthropic) to intelligently clean text"""
        try:
            if self.provider == "ollama":
                return self._polish_with_ollama(raw_text)
            elif self.provider in ("lmstudio", "openai", "openai_compatible"):
                return self._polish_with_openai_compatible(raw_text)
            elif self.provider == "anthropic" and self.client is not None:
                return self._polish_with_anthropic(raw_text)
        except Exception as e:
            print(f"LLM error ({self.provider}): {e}, falling back to regex")

        return None

    def _build_instruction_prompt(self, raw_text: str) -> str:
        """Shared prompt for all providers."""
        return f"""You are a professional text editor for live speech transcription.
Clean up the following text:
- Remove filler words (um, uh, like, you know, basically, literally, actually, kinda, sorta)
- Fix grammar and punctuation
- Keep the original meaning and tone
- Preserve code identifiers (camelCase, snake_case, function_names, ClassNames, etc.)
- Do not add explanations or commentary
- Output ONLY the cleaned text, nothing else

Raw speech:
{raw_text}"""

    def _polish_with_ollama(self, raw_text: str) -> str:
        import json
        import requests

        url = "http://localhost:11434/api/chat"
        prompt = self._build_instruction_prompt(raw_text)

        payload = {
            "model": self.model_name,
            "stream": False,
            "messages": [
                {"role": "system", "content": "You are a fast, efficient text cleaner for speech transcripts."},
                {"role": "user", "content": prompt},
            ],
        }

        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        # Ollama chat API: {"message": {"content": "..."}, ...}
        message = data.get("message") or {}
        content = message.get("content", "").strip()
        return content or None

    def _polish_with_openai_compatible(self, raw_text: str) -> str:
        import requests

        url = self.endpoint
        prompt = self._build_instruction_prompt(raw_text)

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": "You are a fast, efficient text cleaner for speech transcripts."},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 1500,
        }

        headers = {"Content-Type": "application/json"}
        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        choices = data.get("choices") or []
        if not choices:
            return None
        message = choices[0].get("message") or {}
        content = (message.get("content") or "").strip()
        return content or None

    def _polish_with_anthropic(self, raw_text: str) -> str:
        if self.client is None:
            return None

        prompt = self._build_instruction_prompt(raw_text)
        message = self.client.messages.create(
            model=self.model_name,
            max_tokens=1500,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )
        return message.content[0].text.strip() if message.content else None
    
    def polish_with_regex(self, raw_text):
        """Regex-based text cleaning (no API calls needed)."""
        text = (raw_text or "").strip()
        if not text:
            return ""
        
        # Remove common filler words
        filler_words = [
            r'\b(um|uh|ah|er|hmm|like|you know|basically|literally|actually|kinda|sorta|I mean)\b',
            r'\b(and uh|and um|and like)',
        ]
        
        for pattern in filler_words:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Remove excessive spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Fix spacing before punctuation
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        
        # Capitalize first letter
        if text:
            text = text[0].upper() + text[1:]
        
        # Fix common contractions
        contractions = {
            r'\bwanna\b': 'want to',
            r'\bgonna\b': 'going to',
            r'\blooking a\b': "looking at",
            r'\bwants to\b': 'want to',
        }
        
        for pattern, replacement in contractions.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text
    
    def format_for_code(self, text):
        """Format text for code (handle camelCase, snake_case)"""
        # This is a placeholder - actual implementation depends on context
        return text
    
    def format_for_email(self, text):
        """Format text for email"""
        # Capitalize after periods
        text = re.sub(r'([.!?])\s+(\w)', lambda m: m.group(1) + ' ' + m.group(2).upper(), text)
        return text

if __name__ == "__main__":
    polisher = TextPolisher(use_llm=False)
    
    test_cases = [
        "um i think like we should maybe do the thing",
        "so basically um you know like we need to uhh contact the customer",
        "can you send me that file when you get a chance maybe",
    ]
    
    for test in test_cases:
        cleaned = polisher.polish(test)
        print(f"Original: {test}")
        print(f"Cleaned:  {cleaned}")
        print()
