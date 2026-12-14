from config import settings
from db.models import Base, Order, Report


def test_database_url() -> None:
    url = settings.db.database_url
    assert url.startswith("postgresql+asyncpg://")
    assert url.endswith("/reports")


def test_models_are_registered() -> None:
    tables = Base.metadata.tables
    assert {"users", "orders", "reports"} <= set(tables)
    assert {fk.target_fullname for fk in Order.__table__.foreign_keys} == {"users.id"}
    assert {fk.target_fullname for fk in Report.__table__.foreign_keys} == {"users.id"}
