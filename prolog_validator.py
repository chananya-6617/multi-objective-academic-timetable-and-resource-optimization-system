"""
Prolog Validator - Adds intelligence without breaking existing functionality
"""

import os
from pyswip import Prolog
import json

class PrologValidator:
    """Prolog-based validation layer - completely optional, never breaks existing flow"""
    
    def __init__(self):
        self.prolog = None
        self.enabled = False
        
        try:
            if os.path.exists('scheduler.pl'):
                self.prolog = Prolog()
                self.prolog.consult('scheduler.pl')
                self.enabled = True
                print("✅ Prolog validator initialized successfully")
            else:
                print("⚠️ scheduler.pl not found - Prolog validation disabled")
        except Exception as e:
            print(f"⚠️ Prolog not available: {e} - Continuing without Prolog")
    
    def clear_facts(self):
        """Clear all facts from Prolog"""
        if self.enabled:
            try:
                list(self.prolog.query("clear_facts"))
                return True
            except:
                pass
        return False
    
    def load_occupied_slots(self, occupied_list):
        """
        Load occupied slots into Prolog
        occupied_list: list of [teacher_name, day, time, semester]
        """
        if not self.enabled or not occupied_list:
            return False
        
        try:
            # Convert to Prolog-friendly format
            prolog_list = str(occupied_list).replace("'", "")
            query = f"load_occupied({prolog_list})"
            list(self.prolog.query(query))
            return True
        except Exception as e:
            print(f"Prolog load error: {e}")
            return False
    
    def load_teacher_availability(self, availability_list):
        """
        Load teacher availability into Prolog
        availability_list: list of [teacher_name, day, time]
        """
        if not self.enabled or not availability_list:
            return False
        
        try:
            prolog_list = str(availability_list).replace("'", "")
            query = f"load_teacher_availability({prolog_list})"
            list(self.prolog.query(query))
            return True
        except Exception as e:
            print(f"Prolog load error: {e}")
            return False
    
    def check_availability(self, teacher_name, day, time, semester=1):
        """
        Check if teacher is available at given time
        Returns: True if available, False if conflict (or if Prolog disabled)
        """
        if not self.enabled:
            return True  # Always return True when Prolog disabled
        
        try:
            query = f"available({teacher_name}, {day}, '{time}', {semester})"
            result = list(self.prolog.query(query))
            return len(result) > 0
        except Exception as e:
            print(f"Prolog check error: {e}")
            return True  # Default to available on error
    
    def check_teacher_conflict(self, teacher_name, day, time, semester=1):
        """
        Check if teacher has a conflict
        Returns: True if conflict exists
        """
        if not self.enabled:
            return False
        
        try:
            query = f"teacher_conflict({teacher_name}, {day}, '{time}', {semester})"
            result = list(self.prolog.query(query))
            return len(result) > 0
        except:
            return False
    
    def get_available_slots(self, teacher_name, day, semester=1):
        """
        Get all available slots for a teacher on a specific day
        Returns: list of time strings
        """
        if not self.enabled:
            return []
        
        try:
            query = f"all_available_slots({teacher_name}, {day}, {semester}, Slots)"
            result = list(self.prolog.query(query))
            if result and 'Slots' in result[0]:
                return result[0]['Slots']
            return []
        except:
            return []
    
    def suggest_next_slot(self, teacher_name, day, current_time, semester=1):
        """
        Suggest next available time slot
        Returns: suggested time or None
        """
        if not self.enabled:
            return None
        
        try:
            query = f"suggest_next_slot({teacher_name}, {day}, '{current_time}', SuggestedTime)"
            result = list(self.prolog.query(query))
            if result and 'SuggestedTime' in result[0]:
                return result[0]['SuggestedTime']
            return None
        except:
            return None

# Create global instance
prolog_validator = PrologValidator()