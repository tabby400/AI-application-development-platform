from dotenv import load_dotenv
load_dotenv()

import uuid
import json

from app.engine.agents.architect.architect_agent import ArchitectAgent


def main():
    agent = ArchitectAgent()

    payload = {
        "build_id": str(uuid.uuid4()),
        "project_id": str(uuid.uuid4()),
        "prompt": "Build a simple todo app with auth and dashboard"
    }

    print("\n🚀 Starting Architect Agent...\n")

    result = agent.generate_build_spec(payload)

    print("\n================ FINAL BUILDSPEC ================\n")
    print(json.dumps(result, indent=2))
    print("\n=================================================\n")


if __name__ == "__main__":
    main()