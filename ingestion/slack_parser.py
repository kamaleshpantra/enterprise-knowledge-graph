import json
import re
import hashlib
from typing import List, Dict, Any, Tuple
from datetime import datetime

class SlackParser:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.users = self._load_users()

    def _load_users(self) -> Dict[str, Any]:
        try:
            with open(f"{self.data_dir}/users.json", "r") as f:
                users_list = json.load(f)
                return {u["id"]: u for u in users_list}
        except FileNotFoundError:
            print("Warning: users.json not found.")
            return {}

    def _clean_text(self, text: str) -> str:
        # Replace <@USER_ID> with actual user names
        def replace_user(match):
            user_id = match.group(1)
            if user_id in self.users:
                return f"@{self.users[user_id]['name']}"
            return f"@{user_id}"
            
        text = re.sub(r'<@([A-Z0-9]+)>', replace_user, text)
        # Remove URLs
        text = re.sub(r'http[s]?://\S+', '', text)
        return text.strip()

    def _compute_hash(self, text_content: str) -> str:
        return hashlib.md5(text_content.encode('utf-8')).hexdigest()

    def load_and_group_threads(self) -> Dict[str, Dict[str, Any]]:
        """
        Loads messages and groups them into conversation threads.
        Returns: Dict mapping thread_ts to a dictionary containing:
            - 'messages': List of message dicts
            - 'hash': md5 hash of the thread content (for caching)
            - 'text_block': Full formatted text of the thread
        """
        threads = {}
        try:
            with open(f"{self.data_dir}/slack_export.json", "r") as f:
                messages = json.load(f)
                
            for msg in messages:
                if msg.get("type") != "message":
                    continue
                    
                thread_ts = msg.get("thread_ts", msg.get("ts"))
                if not thread_ts:
                    continue
                    
                clean_msg = {
                    "id": msg.get("client_msg_id", msg["ts"]),
                    "user_id": msg.get("user"),
                    "user_name": self.users.get(msg.get("user"), {}).get("name", "Unknown"),
                    "text": self._clean_text(msg.get("text", "")),
                    "timestamp": datetime.fromtimestamp(float(msg["ts"])).isoformat(),
                    "thread_ts": thread_ts
                }
                
                if thread_ts not in threads:
                    threads[thread_ts] = []
                threads[thread_ts].append(clean_msg)
                
            # Sort messages within threads chronologically and format
            structured_threads = {}
            for ts, msgs in threads.items():
                msgs.sort(key=lambda x: x["timestamp"])
                
                # Create the text block
                block = f"--- THREAD {ts} ---\n"
                for msg in msgs:
                    block += f"[{msg['timestamp']}] {msg['user_name']}: {msg['text']}\n"
                
                # Compute hash for caching (skips re-extraction if hash matches)
                thread_hash = self._compute_hash(block)
                
                structured_threads[ts] = {
                    "messages": msgs,
                    "text_block": block,
                    "hash": thread_hash
                }
                
            return structured_threads
            
        except FileNotFoundError:
            print(f"Error: slack_export.json not found in {self.data_dir}")
            return {}

    def get_thread_context_strings(self) -> List[str]:
        """Legacy compatibility wrapper."""
        threads = self.load_and_group_threads()
        return [t["text_block"] for t in threads.values()]

if __name__ == "__main__":
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(script_dir), "data")
    parser = SlackParser(data_dir)
    threads = parser.load_and_group_threads()
    print(f"Loaded {len(threads)} threads.")
    if threads:
        first_ts = list(threads.keys())[0]
        print(f"\nSample Thread Hash: {threads[first_ts]['hash']}")
