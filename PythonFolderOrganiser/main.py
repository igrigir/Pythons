from pathlib import Path

from controllers.app_controller import AppController

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "folder_organiser.db"


def main():
    app = AppController(DB_PATH)
    app.run()


if __name__ == "__main__":
    main()
