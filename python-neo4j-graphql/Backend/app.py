import strawberry
from typing import List
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter
from neo4j import GraphDatabase

# Connect to Neo4j
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "password"))

# Define GraphQL types
@strawberry.type
class Year:
    value: int
    disasters: List["Disaster"]  # forward reference

@strawberry.type
class Disaster:
    type: str
    count: int
    year: Year

# -------- Queries -------- #
@strawberry.type
class Query:

    @strawberry.field
    def disasters(self) -> List[Disaster]:
        with driver.session() as session:
            result = session.run("""
                MATCH (d:Disaster)-[:OCCURRED_IN]->(y:Year)
                RETURN d.type AS type, d.count AS count, y.value AS year
                LIMIT 50
            """)
            return [
                Disaster(
                    type=record["type"],
                    count=record["count"],
                    year=Year(value=record["year"], disasters=[])
                )
                for record in result
            ]

    @strawberry.field
    def years(self) -> List[Year]:
        with driver.session() as session:
            result = session.run("""
                MATCH (y:Year)<-[:OCCURRED_IN]-(d:Disaster)
                RETURN y.value AS year, collect({type: d.type, count: d.count}) AS disasters
                LIMIT 50
            """)
            return [
                Year(
                    value=record["year"],
                    disasters=[
                        Disaster(type=d["type"], count=d["count"], year=Year(value=record["year"], disasters=[]))
                        for d in record["disasters"]
                    ]
                )
                for record in result
            ]

# Build schema
schema = strawberry.Schema(query=Query)

# FastAPI app
app = FastAPI()
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")