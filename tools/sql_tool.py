from pathlib import Path
import duckdb
import pandas as pd


class SQLTool:

    def __init__(self):

        db_path = Path("data/duckdb/credit_risk.db")

        self.conn = duckdb.connect(str(db_path))

    def run(self, query: str) -> pd.DataFrame:

        return self.conn.execute(query).fetchdf()

    def close(self):

        self.conn.close()


if __name__ == "__main__":

    sql_tool = SQLTool()

    query = """
    DESCRIBE model_dataset;
    """

    result = sql_tool.run(query)

    print(result)

    sql_tool.close()