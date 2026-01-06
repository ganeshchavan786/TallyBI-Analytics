import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Check NAVRAS ledger
cursor.execute("SELECT name, email, mobile, gstn, it_pan, bank_name FROM mst_ledger WHERE name LIKE '%NAVRAS%' LIMIT 1")
row = cursor.fetchone()

if row:
    print(f"Name: {row[0]}")
    print(f"Email: {row[1]}")
    print(f"Mobile: {row[2]}")
    print(f"GSTN: {row[3]}")
    print(f"PAN: {row[4]}")
    print(f"Bank: {row[5]}")
else:
    print("No NAVRAS ledger found")

# Count ledgers with email
cursor.execute("SELECT COUNT(*) FROM mst_ledger WHERE email IS NOT NULL AND email != ''")
email_count = cursor.fetchone()[0]
print(f"\nLedgers with email: {email_count}")

# Count ledgers with mobile
cursor.execute("SELECT COUNT(*) FROM mst_ledger WHERE mobile IS NOT NULL AND mobile != ''")
mobile_count = cursor.fetchone()[0]
print(f"Ledgers with mobile: {mobile_count}")

# Count ledgers with GSTN
cursor.execute("SELECT COUNT(*) FROM mst_ledger WHERE gstn IS NOT NULL AND gstn != ''")
gstn_count = cursor.fetchone()[0]
print(f"Ledgers with GSTN: {gstn_count}")

conn.close()
