import os
import boto3

from django.db.backends.postgresql.base import DatabaseWrapper as PostgresDatabaseWrapper


class DatabaseWrapper(PostgresDatabaseWrapper):

    def get_connection_params(self):
        conn_params = super().get_connection_params()

        session = boto3.Session(
            profile_name=os.getenv("AWS_PROFILE") or None,
            region_name=os.getenv("AWS_REGION", "ap-south-1"),
        )

        credentials = session.get_credentials()

        if credentials is None:
            raise RuntimeError("AWS credentials not found.")

        token = session.client("rds").generate_db_auth_token(
            DBHostname=conn_params["host"],
            Port=conn_params["port"],
            DBUsername=conn_params["user"],
            Region=os.getenv("AWS_REGION", "ap-south-1"),
        )

        conn_params["password"] = token
        conn_params["sslmode"] = "require"

        return conn_params
