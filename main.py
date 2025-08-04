import mysql.connector
from tabulate import tabulate
import getpass  # For password input

# ====================
# DATABASE SETUP
# ====================
def setup_database():
    """
    Connects to MySQL, creates the database and the contacts table if they don't exist.
    """
    connection = None  # Initialize connection to None
    try:
        # It's better to ask for the password than to hardcode it.
        # For this project, we'll use a consistent password.
        db_password = "root" 

        # Connect to MySQL server
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password=db_password 
        )
        cursor = connection.cursor()
        
        # Create database if not exists
        cursor.execute("CREATE DATABASE IF NOT EXISTS telephone_directory")
        cursor.execute("USE telephone_directory")
        
        # Create contacts table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(15) UNIQUE NOT NULL,
            email VARCHAR(100),
            address VARCHAR(200),
            relation VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        print("✅ Database and table are ready!")
        return True
    except mysql.connector.Error as err:
        print(f"❌ Database error: {err}")
        print("❌ Please ensure your MySQL server is running and the password is correct.")
        return False
    finally:
        # Ensure connection was successful before trying to close it
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# DATABASE CONNECTION
# ====================
def connect_db():
    """
    Establishes a connection to the telephone_directory database.
    """
    try:
        # --- FIX ---
        # The password was empty here, but "root" in the setup function.
        # They must be the same to connect successfully after setup.
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="root", # Corrected to be consistent
            database="telephone_directory"
        )
    except mysql.connector.Error as err:
        print(f"❌ Connection error: {err}")
        return None

# ====================
# ADD NEW CONTACT
# ====================
def add_contact():
    """
    Prompts user for contact details and adds them to the database.
    """
    connection = None # Initialize connection
    try:
        connection = connect_db()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        print("\n" + "="*50)
        print(" ADD NEW CONTACT ".center(50, "="))
        print("="*50)
        
        name = input("Full Name: ")
        phone = input("Phone Number: ")
        email = input("Email (optional): ")
        address = input("Address (optional): ")
        relation = input("Relation (optional): ")
        
        # Insert into database
        query = """
        INSERT INTO contacts 
        (name, phone, email, address, relation) 
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (name, phone, email, address, relation)
        
        cursor.execute(query, values)
        connection.commit()
        print("\n✅ Contact added successfully!")
    except mysql.connector.Error as err:
        # Handles errors like duplicate phone numbers
        print(f"❌ Error: {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# VIEW ALL CONTACTS
# ====================
def view_contacts():
    """
    Retrieves and displays all contacts from the database in a table.
    """
    connection = None # Initialize connection
    try:
        connection = connect_db()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        # Get all contacts sorted by name
        cursor.execute("SELECT id, name, phone, email, address, relation FROM contacts ORDER BY name")
        contacts = cursor.fetchall()
        
        if not contacts:
            print("\n📭 No contacts found in directory!")
            return
            
        # Display in table format
        headers = ["ID", "Name", "Phone", "Email", "Address", "Relation"]
        print("\n" + tabulate(contacts, headers=headers, tablefmt="grid"))
        print(f"\nTotal contacts: {len(contacts)}")
    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# SEARCH CONTACTS
# ====================
def search_contacts():
    """
    Searches for contacts by name, phone, or relation.
    """
    connection = None # Initialize connection
    try:
        connection = connect_db()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        print("\n" + "="*50)
        print(" SEARCH CONTACTS ".center(50, "="))
        print("="*50)
        print("1. Search by Name")
        print("2. Search by Phone")
        print("3. Search by Relation")
        choice = input("\nChoose search option: ")
        
        query = ""
        params = ()

        if choice == '1':
            name = input("Enter name to search: ")
            query = "SELECT * FROM contacts WHERE name LIKE %s ORDER BY name"
            params = ('%' + name + '%',)
        elif choice == '2':
            phone = input("Enter phone number: ")
            query = "SELECT * FROM contacts WHERE phone = %s"
            params = (phone,)
        elif choice == '3':
            relation = input("Enter relation (e.g., family, friend, work): ")
            query = "SELECT * FROM contacts WHERE relation LIKE %s ORDER BY name"
            params = ('%' + relation + '%',)
        else:
            print("❌ Invalid choice!")
            return
            
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        if not results:
            print("\n🔍 No matching contacts found!")
            return
            
        headers = ["ID", "Name", "Phone", "Email", "Address", "Relation", "Added On"]
        print("\n" + tabulate(results, headers=headers, tablefmt="grid"))
    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# UPDATE CONTACT
# ====================
def update_contact():
    """
    Updates an existing contact's details by their ID.
    """
    connection = None # Initialize connection
    try:
        connection = connect_db()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        contact_id = input("\nEnter Contact ID to update: ")
        
        # Check if contact exists
        cursor.execute("SELECT * FROM contacts WHERE id = %s", (contact_id,))
        contact = cursor.fetchone()
        
        if not contact:
            print("❌ Contact not found!")
            return
            
        print("\nCurrent Contact Details:")
        print(f"Name: {contact[1]}")
        print(f"Phone: {contact[2]}")
        print(f"Email: {contact[3]}")
        print(f"Address: {contact[4]}")
        print(f"Relation: {contact[5]}")
        
        print("\nEnter new details (press Enter to keep current value):")
        name = input(f"Name [{contact[1]}]: ") or contact[1]
        phone = input(f"Phone [{contact[2]}]: ") or contact[2]
        email = input(f"Email [{contact[3]}]: ") or contact[3]
        address = input(f"Address [{contact[4]}]: ") or contact[4]
        relation = input(f"Relation [{contact[5]}]: ") or contact[5]
        
        # Update database
        query = """
        UPDATE contacts 
        SET name = %s, phone = %s, email = %s, address = %s, relation = %s 
        WHERE id = %s
        """
        values = (name, phone, email, address, relation, contact_id)
        
        cursor.execute(query, values)
        connection.commit()
        print("\n✅ Contact updated successfully!")
    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# DELETE CONTACT
# ====================
def delete_contact():
    """
    Deletes a contact from the database by their ID.
    """
    connection = None # Initialize connection
    try:
        connection = connect_db()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        contact_id = input("\nEnter Contact ID to delete: ")
        
        # Get contact name for confirmation
        cursor.execute("SELECT name FROM contacts WHERE id = %s", (contact_id,))
        result = cursor.fetchone()
        
        if not result:
            print("❌ Contact not found!")
            return
            
        confirm = input(f"Are you sure you want to delete {result[0]}? (y/n): ")
        if confirm.lower() == 'y':
            cursor.execute("DELETE FROM contacts WHERE id = %s", (contact_id,))
            connection.commit()
            print("\n✅ Contact deleted successfully!")
        else:
            print("🗑 Deletion canceled.")
    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ====================
# MAIN PROGRAM
# ====================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("Indira Gandhi Memorial High School".center(70))
    print("TELEPHONE DIRECTORY SYSTEM".center(70))
    print(f"STUDENT:Sarbojit Bhattacharjee| CLASS 12 B1 | ROLL: 27".center(70))
    print("COMPUTER SCIENCE PROJECT 2024-2025".center(70))
    print("="*70)
    
    # Setup database
    print("\nSetting up database...")
    if setup_database():
        # Main menu loop
        while True:
            print("\n" + "="*50)
            print(" TELEPHONE DIRECTORY MENU ".center(50, "="))
            print("="*50)
            print("1. Add New Contact")
            print("2. View All Contacts")
            print("3. Search Contacts")
            print("4. Update Contact")
            print("5. Delete Contact")
            print("6. Exit")
            
            choice = input("\nEnter your choice (1-6): ")
            
            if choice == '1':
                add_contact()
            elif choice == '2':
                view_contacts()
            elif choice == '3':
                search_contacts()
            elif choice == '4':
                update_contact()
            elif choice == '5':
                delete_contact()
            elif choice == '6':
                print("\n" + "="*50)
                print(" Thank you for using the Telephone Directory System! ".center(50, "="))
                print("="*50)
                break
            else:
                print("\n❌ Invalid choice! Please enter a number from 1-6.")
            
            # This makes the loop wait for user input before clearing the screen
            # or showing the menu again, improving usability.
            input("\nPress Enter to continue...")
