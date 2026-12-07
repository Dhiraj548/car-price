import os
import sys
import importlib.util

ROOT_DIR = os.path.dirname(__file__)
PROJECT_DIR = os.path.join(ROOT_DIR, "upgraded_car_ai_project")
PROJECT_RUN_PATH = os.path.join(PROJECT_DIR, "run.py")

sys.path.insert(0, PROJECT_DIR)

spec = importlib.util.spec_from_file_location("project_run", PROJECT_RUN_PATH)
project_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(project_run)

app = project_run.app

if __name__ == "__main__":
    app.run(debug=True)
