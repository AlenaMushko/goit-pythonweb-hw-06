from __future__ import annotations

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import stc.my_select as my_select
from stc.database import get_session
from stc.logger import Logger

logger = Logger()


def _select_sort_key(name: str) -> tuple[int, str]:
    suffix = name.split("_", 1)[1]
    return (int(suffix), name) if suffix.isdigit() else (10**9, name)


def run_all_selects(session: Session) -> None:
    select_functions = [
        getattr(my_select, name)
        for name in sorted(
            (n for n in dir(my_select) if n.startswith("select_")),
            key=_select_sort_key,
        )
        if callable(getattr(my_select, name))
    ]

    for fn in select_functions:
        print(f"Running {fn.__name__}...")
        result = fn(session)
        if result is not None:
            print(result)


def main() -> None:
    try:
        with get_session() as session:
            run_all_selects(session)
    except SQLAlchemyError as exc:
        logger.error(f"Database error: {exc}")
        raise


if __name__ == "__main__":
    main()
