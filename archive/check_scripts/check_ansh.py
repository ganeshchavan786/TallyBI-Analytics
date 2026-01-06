import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Check ANSH ENTERPRISES
cursor.execute("""
    SELECT guid, name, email, mobile, gstn, mailing_address, mailing_state, mailing_pincode 
    FROM mst_ledger 
    WHERE name LIKE '%ANSH ENTERPRISES%'
""")

row = cursor.fetchone()
if row:
    print("Database Record:")
    print(f"GUID: {row[0]}")
    print(f"Name: {row[1]}")
    print(f"Email: {row[2]}")
    print(f"Mobile: {row[3]}")
    print(f"GSTN: {row[4]}")
    print(f"Address: {row[5]}")
    print(f"State: {row[6]}")
    print(f"Pincode: {row[7]}")
else:
    print("ANSH ENTERPRISES not found in database")

conn.close()
