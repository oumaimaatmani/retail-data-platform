from ingest import BASE
from sqlalchemy import create_engine
for db in ['retail_oltp','retail_dw']:
    with create_engine(BASE+db).connect() as c: print(c.exec_driver_sql('SELECT current_database(), version()').fetchone())
