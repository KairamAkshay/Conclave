import json
import logging
import asyncio
from pathlib import Path
from datetime import datetime
import platform

logger = logging.getLogger(__name__)

# Very basic local telemetry implementation
class TelemetryService:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.telemetry_file = self.data_dir / "telemetry.jsonl"
        self.enabled = False # Default strictly to OFF
        
    def enable(self):
        self.enabled = True
        logger.info("Telemetry enabled.")
        
    def disable(self):
        self.enabled = False
        logger.info("Telemetry disabled.")
        
    async def log_event(self, event_type: str, payload: dict):
        if not self.enabled:
            return
            
        data = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "platform": platform.system(),
            "payload": payload
        }
        
        try:
            # We append to a local JSONL file for now
            # In a real setup, this might send to a remote endpoint if opted in
            with open(self.telemetry_file, "a") as f:
                f.write(json.dumps(data) + "\n")
        except Exception as e:
            logger.error(f"Failed to log telemetry event: {e}")

telemetry_service = TelemetryService()
