from confluent_kafka import Consumer

import logging
import json
from ingestion.weather_ingest import save_raw




logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)



def msg_process(msg):   
    try:               # decode, parse, save_raw
        text=msg.value().decode("utf-8")
        values = json.loads(text)
        value_city=values["city"]
        value_data=values["data"]
        needed_info=save_raw(value_data,value_city)
        logger.info("Data saved:%s",needed_info)
    except json.JSONDecodeError:
        logger.error("Issue regarding json values in msg_process")
    except KeyError:
        logger.error("Issue regarding missing keys from msg_process")
    return

def consume_loop(consumer, topics):
    try:
        consumer.subscribe(topics)
        logger.info("Subscribed to %s, waiting for messages", topics)
        while True:
            msg = consumer.poll(1.0)
            if msg is None: continue
            if msg.error():
               logger.error("Consumer error: %s", msg.error())         # log it (or raise, as you have)
            else:
                msg_process(msg)
                consumer.commit(message=msg, asynchronous=False)
    except KeyboardInterrupt:
        logger.error("Consumer stopped")
    finally:
        consumer.close()
def run():
    logger.info("Consumer started")
    consumer = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "weather-raw-writer",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
    "group.id": "weather-raw-writer",
    })
    topic = ['weather-raw']
    consume_loop(consumer,topic)

if __name__ == "__main__":
    run()
