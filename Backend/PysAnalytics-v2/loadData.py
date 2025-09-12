import sqlite3
import pandas as pd

# 1. Load CSV file into Pandas
csv_file = "xcel_data.csv"   # replace with your file path
df = pd.read_csv(csv_file)

# 2. Connect to SQLite (creates booking.db if not exists)
conn = sqlite3.connect("pys_booking.db")

# 3. Write DataFrame to SQLite
df.to_sql("BookingView", conn, if_exists="replace", index=False)

print("CSV data loaded into SQLite table 'BookingView' successfully!")

# 4. Verify by querying
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM BookingView;")
print("Total rows:", cursor.fetchone()[0])

# Example query: show first 5 rows
cursor.execute("SELECT CustomerName, BookingAmount, VendorName FROM BookingView LIMIT 5;")
print(cursor.fetchall())

# 5. Close connection
conn.close()