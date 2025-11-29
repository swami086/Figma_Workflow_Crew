#!/usr/bin/env python
import sys
import os
from ux_design_to_figma_file_creator.crew import UxDesignToFigmaFileCreatorCrew

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# This main file is intended to be a way for your to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    inputs = {
        'project_name': 'sample_value',
        'industry': 'sample_value',
        'figma_access_token': os.getenv('FIGMA_ACCESS_TOKEN')
    }
    UxDesignToFigmaFileCreatorCrew().crew().kickoff(inputs=inputs)


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        'project_name': 'sample_value',
        'industry': 'sample_value',
        'figma_access_token': os.getenv('FIGMA_ACCESS_TOKEN')
    }
    try:
        UxDesignToFigmaFileCreatorCrew().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        UxDesignToFigmaFileCreatorCrew().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        'project_name': 'sample_value',
        'industry': 'sample_value',
        'figma_access_token': os.getenv('FIGMA_ACCESS_TOKEN')
    }
    try:
        UxDesignToFigmaFileCreatorCrew().crew().test(n_iterations=int(sys.argv[1]), openai_model_name=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: main.py <command> [<args>]")
        sys.exit(1)

    command = sys.argv[1]
    if command == "run":
        run()
    elif command == "train":
        train()
    elif command == "replay":
        replay()
    elif command == "test":
        test()
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
