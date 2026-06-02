import json
import os
from datetime import datetime


class ResponseStore:
    """Store and retrieve LISA responses for logging and recall."""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = os.path.join(os.getcwd(), log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        self.response_log = os.path.join(self.log_dir, "responses.json")
        self.responses = self._load_responses()
    
    def _load_responses(self):
        """Load responses from file."""
        if os.path.exists(self.response_log):
            try:
                with open(self.response_log, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []
    
    def store(self, speech, action_type="none", action_value=""):
        """Store a response."""
        response = {
            "timestamp": datetime.now().isoformat(),
            "speech": speech,
            "action": {
                "type": action_type,
                "value": action_value
            }
        }
        self.responses.append(response)
        self._save_responses()
        return response
    
    def _save_responses(self):
        """Save responses to file."""
        try:
            with open(self.response_log, "w", encoding="utf-8") as f:
                json.dump(self.responses[-100:], f, indent=2, ensure_ascii=False)  # Keep last 100
        except Exception as e:
            print(f"[ERROR] Failed to save responses: {e}")
    
    def get_last(self, count=10):
        """Get last N responses."""
        return self.responses[-count:]
    
    def get_today(self):
        """Get responses from today."""
        today = datetime.now().date()
        return [r for r in self.responses if datetime.fromisoformat(r["timestamp"]).date() == today]
