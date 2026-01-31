#!/usr/bin/env python3
"""
Script to add status column to existing scKingsat records
Run this script after updating the model to add the status field
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import scKingsat

def add_status_column():
    """Add status column to existing Kingsat records"""
    app = create_app()
    
    with app.app_context():
        try:
            # Get all existing Kingsat records
            kingsats = scKingsat.query.all()
            print(f"Found {len(kingsats)} existing Kingsat records")
            
            updated_count = 0
            for kingsat in kingsats:
                # Set default status to 2 (auto) for existing records
                if not hasattr(kingsat, 'status') or kingsat.status is None:
                    kingsat.status = 2
                    updated_count += 1
                    print(f"Updated Kingsat ID {kingsat.id} (MMSI: {kingsat.mmsi}) - status set to Auto")
            
            if updated_count > 0:
                db.session.commit()
                print(f"Successfully updated {updated_count} Kingsat records")
            else:
                print("No records needed updating")
                
        except Exception as e:
            print(f"Error updating Kingsat records: {e}")
            db.session.rollback()
            return False
    
    return True

if __name__ == "__main__":
    print("Adding status column to existing Kingsat records...")
    success = add_status_column()
    if success:
        print("Migration completed successfully!")
    else:
        print("Migration failed!")
        sys.exit(1)

