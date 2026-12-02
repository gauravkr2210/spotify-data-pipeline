
from src.database import get_engine


def get_db():

    engine = get_engine()

    with engine.connect() as connection:

        yield connection
