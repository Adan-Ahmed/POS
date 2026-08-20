from __future__ import annotations

from database.schema import create_tables, seed_data
from models.user import User
from ui.dashboard import Dashboard
from ui.login import LoginWindow


def launch_dashboard(user: User) -> None:
    dashboard = Dashboard(user)
    dashboard.run()


def main() -> None:
    try:
        create_tables()
        seed_data()
    except Exception as exc:
        raise RuntimeError(f"Could not initialize database. Verify SQL Server is running and update database/db.py or environment variables. Details: {exc}") from exc

    login = LoginWindow(on_success=launch_dashboard)
    login.run()


if __name__ == "__main__":
    main()
