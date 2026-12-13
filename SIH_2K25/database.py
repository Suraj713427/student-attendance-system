#!/usr/bin/env python3
"""
Database configuration and initialization
"""

import os
from flask import Flask
from pathlib import Path

# Database configuration
import os
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(PROJECT_ROOT, 'attendance_system.db')
DATABASE_URL = os.getenv('DATABASE_URL', f'sqlite:///{DATABASE_PATH}')
# For production, use PostgreSQL:
# DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/attendance_db')

def create_app():
    """Create and configure Flask app with database"""
    app = Flask(__name__)

    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }

    # Initialize database
    from models import db, db_manager
    db.init_app(app)

    # Create tables
    with app.app_context():
        db.create_all()
        print("✅ Database tables created/verified")

    return app

def init_database():
    """Initialize database and migrate existing data"""
    app = create_app()

    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized")

        # Migrate existing data
        from models import db_manager
        db_manager.migrate_from_files()

def reset_database():
    """Reset database (WARNING: Deletes all data)"""
    app = create_app()

    with app.app_context():
        from models import db
        db.drop_all()
        db.create_all()
        print("✅ Database reset")

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == 'init':
            print("🔄 Initializing database...")
            init_database()
        elif command == 'reset':
            confirm = input("⚠️ This will DELETE ALL DATA. Continue? (yes/no): ")
            if confirm.lower() == 'yes':
                reset_database()
            else:
                print("❌ Operation cancelled")
        elif command == 'migrate':
            print("🔄 Migrating existing data...")
            app = create_app()
            with app.app_context():
                from models import db_manager
                db_manager.migrate_from_files()
        else:
            print("Usage: python database.py [init|reset|migrate]")
    else:
        print("Database management script")
        print("Usage: python database.py [init|reset|migrate]")