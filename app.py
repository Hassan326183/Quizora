# Start Quizora from the project root.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

from src.app import create_app

if __name__ == '__main__':
    create_app().run(host="0.0.0.0", port=5001)