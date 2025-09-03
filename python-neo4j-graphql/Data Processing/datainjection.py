from neo4j import GraphDatabase
import pandas as pd

# Load CSV
df = pd.read_csv("disaster-events-new.csv")

# Connect to Neo4j
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))

def load_data(tx, disaster, year, count):
    tx.run("""
        MERGE (y:Year {value: $year})
        MERGE (d:Disaster {type: $disaster, count: $count})
        MERGE (d)-[:OCCURRED_IN]->(y)
    """, disaster=disaster, year=year, count=count)

with driver.session() as session:
    for _, row in df.iterrows():
        session.execute_write(load_data, row["Entity"], int(row["Year"]), int(row["Disasters"]))
