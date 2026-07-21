"""
Check if Flask app can see the departments
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.getcwd())

from app import app, db
from models import Department

with app.app_context():
    print("=" * 50)
    print("Checking Flask Database Connection")
    print("=" * 50)
    
    # Check if tables exist
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"\nTables in database: {tables}")
    
    # Check departments
    depts = Department.query.all()
    print(f"\nDepartments in Flask app: {len(depts)}")
    
    for dept in depts:
        print(f"  ID: {dept.id}, Code: {dept.code}, Name: {dept.name}")
    
    if len(depts) == 0:
        print("\n⚠️ No departments found! Creating them now...")
        
        # Add departments directly
        depts_to_add = [
            Department(code="CSE", name="Computer Science Engineering", building="Block A"),
            Department(code="AIML", name="Artificial Intelligence & Machine Learning", building="Block B"),
            Department(code="ECE", name="Electronics & Communication Engineering", building="Block C"),
            Department(code="EEE", name="Electrical & Electronics Engineering", building="Block D"),
            Department(code="ME", name="Mechanical Engineering", building="Block E"),
            Department(code="CE", name="Civil Engineering", building="Block F"),
            Department(code="IT", name="Information Technology", building="Block G"),
        ]
        
        for dept in depts_to_add:
            db.session.add(dept)
        
        db.session.commit()
        
        # Verify
        new_depts = Department.query.all()
        print(f"\n✅ Added {len(new_depts)} departments!")
        for dept in new_depts:
            print(f"  {dept.code} - {dept.name}")
    
    print("\n" + "=" * 50)