from dataclasses import dataclass, field
from typing import Any


@dataclass
class Concept:
    type: str
    title: str
    database_type: str
    resource: str | None = None
    description: str | None = None
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    body: str = ""


@dataclass
class ForeignKey:
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]


@dataclass
class Column:
    name: str
    type: str
    nullable: bool
    primary_key: bool
    default: str | None


@dataclass
class Table:
    name: str
    columns: list[Column]
    foreign_keys: list[ForeignKey]


@dataclass
class View:
    name: str
    sql: str


@dataclass
class Database:
    name: str
    path: str
    tables: list[Table] = field(default_factory=list)
    views: list[View] = field(default_factory=list)
