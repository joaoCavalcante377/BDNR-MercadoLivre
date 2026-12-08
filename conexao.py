# Conexões com os bancos. As credenciais ficam no arquivo .env (fora do git).
# pip install -r requirements.txt   (cassandra-driver==3.30.1 pyasyncore neo4j pymongo redis python-dotenv certifi)
import os
from pathlib import Path

from dotenv import load_dotenv

PASTA = Path(__file__).parent
load_dotenv(PASTA / ".env")


def mongo():
    import certifi
    from pymongo import MongoClient
    from pymongo.server_api import ServerApi
    client = MongoClient(os.environ["MONGO_URI"], server_api=ServerApi("1"), tlsCAFile=certifi.where())
    return client.mercadoLivre


def redis_con():
    import redis
    return redis.Redis(host=os.environ["REDIS_HOST"],
                       port=int(os.environ["REDIS_PORT"]),
                       username=os.environ.get("REDIS_USER", "default"),
                       password=os.environ["REDIS_PASSWORD"],
                       decode_responses=True)


def cassandra():
    from cassandra.cluster import Cluster
    from cassandra.auth import PlainTextAuthProvider
    cloud = {"secure_connect_bundle": str(PASTA / "secure-connect-mercadolivre.zip")}
    auth = PlainTextAuthProvider("token", os.environ["ASTRA_DB_TOKEN"])
    cluster = Cluster(cloud=cloud, auth_provider=auth)
    return cluster, cluster.connect("mercadolivre")


def neo4j():
    import certifi
    from neo4j import GraphDatabase, TrustCustomCAs
    # O Python do Windows não reconhece a CA do Aura; usa a lista de CAs do certifi.
    # Com encrypted=True a URI fica neo4j:// (o "+s" já implica criptografia).
    uri = os.environ["NEO4J_URI"].replace("neo4j+s://", "neo4j://")
    return GraphDatabase.driver(uri, encrypted=True, trusted_certificates=TrustCustomCAs(certifi.where()),
                                auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"]))
