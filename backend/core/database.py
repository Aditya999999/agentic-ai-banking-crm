from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper function for our Langgraph workflow to execute SQL queries directly against the database
def execute_read_only_query(query: str):
    if any(keyword in query.upper() for keyword in ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER"]):
        return {"error": "Only read-only queries are allowed."}
    with engine.connect() as connection:
        try:
            logger.info(f"------Database Connection Established------")
            logger.info(f"Executing SQL query: {query}")
            result = connection.execute(text(query))
            # Fetch all rows and convert them to a list of dictionaries
            rows = [dict(row) for row in result.mappings()]
            logger.info(f"Query results: {rows}")
            return rows
        except Exception as e:
            logger.error(f"Error occurred while executing SQL query: {query}. Error: {str(e)}")
            return {"error": str(e)}