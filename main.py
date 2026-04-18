from stc.database import get_session


def main() -> None:
    session = get_session()
    try:
        ...
        # result = select_1(session)
        # for row in result:
        #     print(row)
    finally:
        session.close()


if __name__ == "__main__":
    main()
