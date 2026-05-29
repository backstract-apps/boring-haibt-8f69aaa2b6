

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-2f89fd4329b14426b69e7ba9a0f8eca7-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAwNTY4NDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU3M2E3LWUzMDEtN2Q2My1hODQ4LTg4YzQzNmVkNDY2NSJdfSwicnciOnsibnMiOlsiMDE5ZTczYTctZTMwMS03ZDYzLWE4NDgtODhjNDM2ZWQ0NjY1Il19fSwicmlkIjoiMjVjMDBjNTQtMTAwOC00MjliLTljNTktYWNhZDlmMDEwYTlmIn0.WbKZwp0tvhmLFLuNYKfQCwe1ItiP4mqY1PwZXsIRDPSBPg7fwzQZgVNgC5eA4_GhxjU8hqTcQfolUfZWSyL6BQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

