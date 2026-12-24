from confluent_kafka import Producer
import logging
import json
from ingestion.weather_ingest import CITIES, fetch_weather
from datetime import datetime, timezone


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

def report(err,msg):
    if err is not None:
        logger.error("Delivery failed: %s", err)
    else:
      logger.info("Delivered to %s [partition %d] at offset %d",msg.topic(), msg.partition(), msg.offset())



def run():
        logger.info("Producer run started for %d cities", len(CITIES))
        producer=Producer({'bootstrap.servers':'localhost:9092'})
        topic='weather-raw'
        for city, (lat, lon) in CITIES.items():
            try:
                data = fetch_weather(lat, lon)
                message = {
                            "city": city,
                            "ingested_at": datetime.now(timezone.utc).isoformat(),
                            "data": data,
                        }
                producer.produce(topic, key=city, value=json.dumps(message), callback=report)
            except Exception:
                logger.exception("Failed to queue %s", city)
        producer.flush()



if __name__ == "__main__":
    run()

