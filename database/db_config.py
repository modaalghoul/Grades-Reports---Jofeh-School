import config
import os

# Get the project root directory
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(ROOT_DIR, 'database')

# Ensure database directory exists
os.makedirs(DB_DIR, exist_ok=True)

DATABASE_CONFIG = {
    'type': 'sqlite',
    'name': f'{config.DATABASE_NAME}.db',
    'path': os.path.join(DB_DIR, f'{config.DATABASE_NAME}.db'),
    # Keep PostgreSQL settings for future reference
    'postgres': {
        'host': 'localhost',
        'port': '5432',
        'database': f'{config.DATABASE_NAME}.db',
    }
}