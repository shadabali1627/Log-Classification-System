import json
import re
from typing import Dict, Optional

class RegexProcessor:
    def __init__(self, patterns_path: str = "resources/regex_patterns.json"):
        self.regex_patterns = self._load_patterns(patterns_path)

    def _load_patterns(self, path: str) -> Dict[str, str]:
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    def classify(self, log_text: str) -> Optional[str]:
        for category, pattern in self.regex_patterns.items():
            if re.match(pattern, log_text, re.IGNORECASE):
                return category
        return None
