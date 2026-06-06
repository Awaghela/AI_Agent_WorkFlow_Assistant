import os
from contextlib import contextmanager
from typing import Dict, Iterable, List

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/workflow_agent")
engine: Engine = create_engine(DATABASE_URL, pool_pre_ping=True)


@contextmanager
def db_connection():
    with engine.connect() as conn:
        yield conn


def init_db() -> None:
    with db_connection() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS workflow_documents (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                doc_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS workflow_dependencies (
                id SERIAL PRIMARY KEY,
                workflow_name TEXT NOT NULL,
                upstream_name TEXT NOT NULL
            );
        """))
        conn.commit()


def clear_seed_data() -> None:
    with db_connection() as conn:
        conn.execute(text("DELETE FROM workflow_dependencies;"))
        conn.execute(text("DELETE FROM workflow_documents;"))
        conn.commit()


def insert_documents(documents: Iterable[Dict[str, str]]) -> None:
    with db_connection() as conn:
        for doc in documents:
            conn.execute(
                text("""
                    INSERT INTO workflow_documents (title, content, doc_type)
                    VALUES (:title, :content, :doc_type)
                """),
                doc,
            )
        conn.commit()


def insert_dependencies(dependencies: Iterable[Dict[str, str]]) -> None:
    with db_connection() as conn:
        for dep in dependencies:
            conn.execute(
                text("""
                    INSERT INTO workflow_dependencies (workflow_name, upstream_name)
                    VALUES (:workflow_name, :upstream_name)
                """),
                dep,
            )
        conn.commit()


def search_documents(query: str, doc_type: str | None = None, limit: int = 8) -> List[Dict[str, str]]:
    terms = [term.strip().lower() for term in query.replace("?", " ").replace(",", " ").split() if len(term.strip()) > 2]
    # Prefer entity-like terms but keep fallback broad enough for demo.
    keyword_clauses = []
    params: Dict[str, str | int] = {"limit": limit}
    for i, term in enumerate(terms[:8]):
        params[f"term_{i}"] = f"%{term}%"
        keyword_clauses.append(f"LOWER(title || ' ' || content) LIKE :term_{i}")

    where = " OR ".join(keyword_clauses) if keyword_clauses else "TRUE"
    if doc_type:
        where = f"({where}) AND doc_type = :doc_type"
        params["doc_type"] = doc_type

    sql = text(f"""
        SELECT title, content, doc_type
        FROM workflow_documents
        WHERE {where}
        ORDER BY created_at DESC
        LIMIT :limit
    """)
    with db_connection() as conn:
        result = conn.execute(sql, params)
        return [dict(row._mapping) for row in result]


def list_workflows() -> List[str]:
    with db_connection() as conn:
        result = conn.execute(text("""
            SELECT DISTINCT workflow_name FROM workflow_dependencies
            UNION
            SELECT DISTINCT upstream_name FROM workflow_dependencies
            ORDER BY workflow_name
        """))
        return [row[0] for row in result]


def get_downstream(workflow_name: str) -> List[str]:
    with db_connection() as conn:
        result = conn.execute(
            text("""
                SELECT workflow_name
                FROM workflow_dependencies
                WHERE LOWER(upstream_name) = LOWER(:workflow_name)
                ORDER BY workflow_name
            """),
            {"workflow_name": workflow_name},
        )
        return [row[0] for row in result]


def get_upstream(workflow_name: str) -> List[str]:
    with db_connection() as conn:
        result = conn.execute(
            text("""
                SELECT upstream_name
                FROM workflow_dependencies
                WHERE LOWER(workflow_name) = LOWER(:workflow_name)
                ORDER BY upstream_name
            """),
            {"workflow_name": workflow_name},
        )
        return [row[0] for row in result]