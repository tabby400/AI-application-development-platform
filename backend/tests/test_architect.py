from app.engine.agents.architect import ArchitectAgent


def run_test():
    agent = ArchitectAgent()

    result = agent.generate_build_spec("Build an Airbnb clone")

    print("\n===== BUILD SPEC OUTPUT =====\n")
    print(result)
    print("\n=============================\n")


if __name__ == "__main__":
    run_test()