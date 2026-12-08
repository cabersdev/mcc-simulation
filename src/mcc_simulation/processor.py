import json, asyncio
from datetime import datetime
from kafka import KafkaConsumer
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from .config import settings
from .models import Base, Telemetry

# Setup OTel
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.otel_endpoint, insecure=True))
)
tracer = trace.get_tracer(__name__)

engine = create_async_engine(settings.database_url)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def process():
    consumer = KafkaConsumer(
        "mcc.telemetry",
        bootstrap_servers=settings.kafka_bootstrap,
        value_deserializer=lambda m: json.loads(m.payload.decode()),
        auto_offset_reset="earliest",
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    for msg in consumer:
        with tracer.start_as_current_span("process_telemetry") as span:
            data = msg.value
            span.set_attribute("frame_id", data["frame_id"])
            async with async_session() as session:
                telemetry = Telemetry(
                    time=datetime.fromtimestamp(data["ts"]),
                    rocket_id="sim",
                    frame_id=data["frame_id"],
                    pressure_bar=data["values"]["pressure_bar"],
                    temperature_c=data["values"]["temperature_c"],
                    accel_g=data["values"]["accel_g"],
                )
                session.add(telemetry)
                await session.commit()
            print(f"Salvato frame {data['frame_id']}")

if __name__ == "__main__":
    asyncio.run(process())
