import contextlib
import logging
import os
import sqlite3
from typing import Any, List

from rich import print

logger = logging.getLogger(__name__)

DB_FILENAME = os.path.realpath("data/test.db")


def _get_connection() -> sqlite3.Connection:
    try:
        conn = sqlite3.connect(DB_FILENAME)
    except sqlite3.Error:
        logger.exception("Unable to get database")
        raise
    else:
        return conn


@contextlib.contextmanager
def connection_context():
    conn = _get_connection()
    cur = conn.cursor()

    yield cur

    conn.commit()
    cur.close()
    conn.close()


def get_challenges_for_candidate(cpf: str) -> List[Any]:
    query = '''
    SELECT title, score FROM challenges c
    JOIN users u
        ON u.id = c.user_id
    WHERE u.cpf = ?;
    '''

    print('-' * 50)
    # cpf больше не склеивается с SQL-текстом.
    # Логируем значение отдельно, чтобы не превращать пользовательский ввод в SQL-команду.
    print(f'[bold]Executing parameterized query for cpf:[/bold] [yellow]{cpf}[/yellow]')
    print(f"[bold]{'-' * 50}[/bold]")

    with connection_context() as cur:
        # Критическое исправление: передаем пользовательский ввод как параметр.
        # sqlite3 воспринимает cpf как данные, поэтому payload не меняет структуру SQL-запроса.
        cur.execute(query, (cpf,))
        results = cur.fetchall()

    return results