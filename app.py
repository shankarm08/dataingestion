import pandas as pd
import sqlite3
import time
import schedule
from datetime import datetime

DB_NAME="sales.db"
CSV_FILE="data.csv"
REPORT_FILE="report.csv"


def create_db():
    conn=sqlite3.connect(DB_NAME)
    cursor=conn.cursor()

    cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    amount REAL,
    created_at TEXT
)
""")
    
    conn.commit()
    conn.close()


#ingest data

def ingest_data():
    print("ingesting data")
    df=pd.read_csv(CSV_FILE,header=0)
    df.columns=['name','amount']
    print(df.columns)
    print(df.shape)
    print(df.head())

    

    # df['amount']=df[df['amount']>0]

    conn=sqlite3.connect(DB_NAME)
    cursor=conn.cursor()

    for _, row in df.iterrows():
        cursor.execute("""
          INSERT INTO sales(name,amount,created_at)
          VALUES(?,?,?)
        """,(row['name'],row['amount'],
datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        
    
    conn.commit()
    conn.close()


def generate_report():
    print("Generating report")

    conn=sqlite3.connect(DB_NAME)

    query="""
      SELECT name,SUM(amount)as total
      FROM sales
      GROUP BY name
    """

    df=pd.read_sql(query,conn)
    df.to_csv(REPORT_FILE,index=False)

    conn.close()

    print("report created in report.csv")


def run_pipeline():
    print("running pipeline",datetime.now())

    try:
       create_db()
       ingest_data()
       generate_report()
    except Exception as e:
      print("Error",e)

schedule.every(10).seconds.do(run_pipeline)

print("scheduler started")

while True:
    schedule.run_pending()
    time.sleep(1)


   

