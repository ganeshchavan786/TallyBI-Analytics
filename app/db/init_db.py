"""
Database Initialization
Creates tables and initial data
"""
from pathlib import Path
from sqlalchemy import text

from app.db.session import engine
from app.db.base import Base
from app.core.logging import logger


def init_database():
    """
    Initialize database with schema
    Creates all tables defined in SQLAlchemy models
    """
    try:
        # Check if database file exists
        db_path = Path("tally.db")
        is_new_db = not db_path.exists()
        
        if is_new_db:
            logger.info("Creating new database...")
            
            # Create tables from SQL file
            sql_file = Path("database-structure.sql")
            
            if sql_file.exists():
                logger.info("Executing database schema from SQL file...")
                with open(sql_file, 'r', encoding='utf-8') as f:
                    sql_script = f.read()
                
                # Execute SQL script
                with engine.connect() as conn:
                    # Split by semicolon and execute each statement
                    for statement in sql_script.split(';'):
                        statement = statement.strip()
                        if statement:
                            conn.execute(text(statement))
                    conn.commit()
                
                logger.info("Database schema created successfully")
            else:
                logger.warning("SQL schema file not found, creating from SQLAlchemy models")
                Base.metadata.create_all(bind=engine)
        else:
            logger.info("Database already exists")
        
        # Verify tables
        with engine.connect() as conn:
            result = conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ))
            tables = [row[0] for row in result]
            logger.info(f"Database tables: {', '.join(tables)}")
        
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise


if __name__ == "__main__":
    init_database()
