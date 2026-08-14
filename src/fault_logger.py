"""ISO 26262 Diagnostic Trouble Code (DTC) Fault Logger."""

from typing import List, Dict, Any
import time


class FaultLogger:
    """Manages ECU Diagnostic Trouble Codes (DTCs) and Freeze Frames."""

    DTC_C0035_WHEEL_SPEED_SENSOR = "DTC_C0035_WHEEL_SPEED_FAULT"
    DTC_C006B_STABILITY_CONTROL = "DTC_C006B_STABILITY_FAULT"
    DTC_C0090_ASIL_SAFETY_VIOLATION = "DTC_C0090_ASIL_SAFETY_VIOLATION"

    def __init__(self):
        self.dtc_list: List[Dict[str, Any]] = []

    def log_fault(self, dtc_code: str, description: str, data: Dict[str, Any]) -> None:
        """Log a DTC fault entry with timestamp and freeze frame telemetry."""
        entry = {
            "dtc_code": dtc_code,
            "description": description,
            "timestamp": time.time(),
            "freeze_frame": data
        }
        self.dtc_list.append(entry)

    def get_active_dtcs(self) -> List[str]:
        """Return list of active DTC codes."""
        return [item["dtc_code"] for item in self.dtc_list]
