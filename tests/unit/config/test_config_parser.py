import pytest
from pathlib import Path

from config.config_parser import ProjectConfigParser


@pytest.fixture
def config_dir():
    return Path(__file__).resolve().parents[3] / "src" / "restaurant_sys" / "config"


@pytest.fixture
def temp_config_file(config_dir):
    path = config_dir / "test_runtime.conf"
    contents = """
[DATABASE]
ENGINE = postgresql
NAME = restaurant
USER = dbuser
PASSWORD = secret
HOST = db.local
PORT = 5433

[LOGGING]
LEVEL = DEBUG
FILE_PATH = logs/test.log
MAX_FILE_SIZE = 5
BACKUP_COUNT = 2

[FEATURES]
FLAGS = alpha, beta , gamma
""".strip()
    path.write_text(contents)
    try:
        yield path.name
    finally:
        if path.exists():
            path.unlink()


def test_project_config_parser_reads_and_converts_values(temp_config_file):
    parser = ProjectConfigParser(config_file=temp_config_file)

    db_config = parser.get_database_config()
    assert db_config == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "restaurant",
        "USER": "dbuser",
        "PASSWORD": "secret",
        "HOST": "db.local",
        "PORT": "5433",
    }

    logging_config = parser.get_logging_config()
    file_path = Path(logging_config["handlers"]["file"]["filename"])
    assert file_path.name == "test.log"
    assert file_path.parent.name == "logs"
    assert logging_config["handlers"]["file"]["maxBytes"] == 5 * 1024 * 1024
    assert logging_config["handlers"]["file"]["backupCount"] == 2

    flags = parser.get_list("FEATURES", "FLAGS")
    assert flags == ["alpha", "beta", "gamma"]

    assert parser.get_boolean("FEATURES", "ENABLED", fallback=True) is True
    assert parser.get_int("LOGGING", "MISSING", fallback=9) == 9
    assert parser.get_float("FEATURES", "TIMEOUT", fallback=1.5) == 1.5


def test_project_config_parser_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        ProjectConfigParser(config_file="does_not_exist.conf")
