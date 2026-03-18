import re

def detect_mode(command):
    """Detect if user wants Previous or Current report."""
    if not command:
        return "UNKNOWN"

    command = command.lower()

    if any(word in command for word in ["previous", "old", "last", "history", "purana"]):
        return "PREVIOUS"
    elif any(word in command for word in ["current", "now", "live", "real", "abhi"]):
        return "CURRENT"
    else:
        return "UNKNOWN"


def extract_machine_factory(command):
    """Extract Machine ID (MCH-XXX) and Factory ID (FCT-XXX) from spoken command."""
    command = command.upper().replace(" ", "")

    machine_match = re.search(r"MCH-?\d+", command)
    factory_match = re.search(r"FCT-?[A-Z0-9]+", command)

    # Normalize: ensure format is MCH-101 not MCH101
    machine_id = machine_match.group().replace("MCH", "MCH-").replace("MCH--", "MCH-") if machine_match else None
    factory_id = factory_match.group().replace("FCT", "FCT-").replace("FCT--", "FCT-") if factory_match else None

    return machine_id, factory_id