from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda
from diagrams.aws.analytics import Kinesis, Glue
from diagrams.aws.database import Dynamodb
from diagrams.aws.storage import S3
from diagrams.aws.integration import SQS
from diagrams.aws.ml import Sagemaker
from diagrams.aws.management import Cloudwatch
from diagrams.aws.security import IAM
from diagrams.aws.network import APIGateway

# Icons (usuarios / dispositivos)
from diagrams.onprem.client import User, Client
from diagrams.generic.device import Mobile

with Diagram(" Real-Time Fraud Detection Platform - End-to-End Architecture", show=True, direction="LR"):

    # Usuarios
    user = User("End User")
    web = Client("Web App (Laptop)")
    mobile = Mobile("Mobile App")

    # Ingesta
    with Cluster("Streaming Ingestion"):
        transactions = Kinesis("Transaction Stream")
        queue = SQS("Buffer Queue")

    # Procesamiento en tiempo real
    with Cluster("Real-Time Processing"):
        enrich = Lambda("Enrichment\n(Profile, Geo, History)")
        features = Lambda("Feature Engineering\n(Velocity, Windows)")

    # Motor de decisión
    with Cluster("Decision Engine"):
        api = APIGateway("Inference API")
        model = Sagemaker("Fraud Model")
        rules = Lambda("Rule Engine")
        decision = Lambda("Decision Logic\n(Approve/Block/Review)")

    # Persistencia
    with Cluster("Storage Layer"):
        datalake = S3("Data Lake (Historical)")
        db = Dynamodb("Transactional DB")

    # Batch + ML Ops
    with Cluster("Batch & MLOps"):
        batch = Glue("Batch Processing")
        training = Sagemaker("Model Training")
        registry = S3("Model Registry")

    # Observabilidad & Gobierno
    with Cluster("Observability & Governance"):
        monitoring = Cloudwatch("Metrics & Logs")
        security = IAM("Access Control")

    # Flujo usuarios → sistema
    user >> web >> api
    user >> mobile >> api

    # Flujo principal
    api >> transactions >> queue >> enrich >> features >> api
    api >> model
    api >> rules
    model >> decision
    rules >> decision

    # Acciones
    decision >> db
    decision >> datalake

    # Batch training
    datalake >> batch >> training >> registry
    registry >> model

    # Observabilidad
    enrich >> monitoring
    features >> monitoring
    decision >> monitoring
    api >> monitoring

    # Seguridad
    security >> api
    security >> db