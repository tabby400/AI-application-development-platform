from datetime import datetime


def activity_banner(name: str, payload=None):
    print("\n" + "=" * 40)
    print(f">>> ENTERED {name.upper()} ACTIVITY <<<")
    print(f"Timestamp: {datetime.utcnow().isoformat()}")

    if payload is not None:
        print(f"Payload type: {type(payload)}")

        if isinstance(payload, dict):
            print(f"Payload keys: {list(payload.keys())}")
        else:
            print(f"Payload: {payload}")

    print("=" * 40 + "\n")