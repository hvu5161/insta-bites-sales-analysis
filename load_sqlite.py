import sqlite3 
import pandas as pd 
df = pd.read_csv('restaurant_sales.csv') 
conn = sqlite3.connect('insta_bites.db') 
df.to_sql('sales', conn, index=False, if_exists='replace') 
conn.close() 
print('Loaded', len(df), 'rows into insta_bites.db')