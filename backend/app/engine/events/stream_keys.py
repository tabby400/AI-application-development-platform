def build_stream_key(build_id: str) -> str:
    return f"build:{build_id}:events"