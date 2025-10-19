#!/usr/bin/env python3
"""
Kafka Consumer for API Metrics
Reads metrics from Kafka and writes to InfluxDB
"""

import json
import os
import signal
import sys
from datetime import datetime
from typing import Dict, Any

from confluent_kafka import Consumer, KafkaError, KafkaException
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from loguru import logger
from pydantic import BaseModel, Field


# Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'api-metrics')
KAFKA_GROUP_ID = os.getenv('KAFKA_GROUP_ID', 'metrics-consumer-group')

INFLUXDB_URL = os.getenv('INFLUXDB_URL', 'http://localhost:8086')
INFLUXDB_TOKEN = os.getenv('INFLUXDB_TOKEN', 'my-super-secret-auth-token')
INFLUXDB_ORG = os.getenv('INFLUXDB_ORG', 'my-org')
INFLUXDB_BUCKET = os.getenv('INFLUXDB_BUCKET', 'api-metrics')


class ApiMetric(BaseModel):
    """Data model for API metrics"""
    request_id: str | None = Field(alias='requestId', default=None)
    method: str
    path: str
    query_params: str | None = Field(alias='queryParams', default=None)
    status_code: int | None = Field(alias='statusCode', default=None)
    latency_ms: int | None = Field(alias='latencyMs', default=None)
    timestamp: str | int  # Accept both string and int
    client_id: str | None = Field(alias='clientId', default='anonymous')
    client_ip: str | None = Field(alias='client_ip', default=None)  # Also accept snake_case
    user_agent: str | None = Field(alias='userAgent', default=None)
    target_uri: str | None = Field(alias='targetUri', default=None)
    error_message: str | None = Field(alias='errorMessage', default=None)
    custom_headers: Dict[str, str] | None = Field(alias='customHeaders', default=None)

    class Config:
        populate_by_name = True
        
    @property
    def normalized_timestamp(self) -> datetime:
        """Convert timestamp to datetime"""
        if isinstance(self.timestamp, int):
            # Unix timestamp in milliseconds
            return datetime.fromtimestamp(self.timestamp / 1000, tz=timezone.utc)
        else:
            # ISO format string
            return datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))


class MetricsConsumer:
    """Kafka consumer that writes metrics to InfluxDB"""
    
    def __init__(self):
        self.running = True
        self.consumer = self._create_consumer()
        self.influx_client = self._create_influx_client()
        self.write_api = self.influx_client.write_api(write_options=SYNCHRONOUS)
        
        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._shutdown)
        signal.signal(signal.SIGTERM, self._shutdown)
        
        logger.info("MetricsConsumer initialized")
    
    def _create_consumer(self) -> Consumer:
        """Create Kafka consumer"""
        conf = {
            'bootstrap.servers': KAFKA_BOOTSTRAP_SERVERS,
            'group.id': KAFKA_GROUP_ID,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True,
            'auto.commit.interval.ms': 5000,
            'session.timeout.ms': 45000,
            'max.poll.interval.ms': 300000,
        }
        
        consumer = Consumer(conf)
        consumer.subscribe([KAFKA_TOPIC])
        logger.info(f"Subscribed to Kafka topic: {KAFKA_TOPIC}")
        return consumer
    
    def _create_influx_client(self) -> InfluxDBClient:
        """Create InfluxDB client"""
        client = InfluxDBClient(
            url=INFLUXDB_URL,
            token=INFLUXDB_TOKEN,
            org=INFLUXDB_ORG
        )
        logger.info(f"Connected to InfluxDB at {INFLUXDB_URL}")
        return client
    
    def _shutdown(self, signum, frame):
        """Handle graceful shutdown"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def _convert_to_influx_point(self, metric: ApiMetric) -> Point:
        """Convert ApiMetric to InfluxDB Point"""
        
        # Parse timestamp
        try:
            timestamp = datetime.fromisoformat(metric.timestamp.replace('Z', '+00:00'))
        except Exception as e:
            logger.warning(f"Failed to parse timestamp: {e}, using current time")
            timestamp = datetime.utcnow()
        
        # Create point with measurement name
        point = Point("api_request") \
            .time(timestamp, WritePrecision.MS)
        
        # Add tags (indexed fields for filtering/grouping)
        point.tag("method", metric.method)
        point.tag("path", metric.path)
        point.tag("client_id", metric.client_id)
        
        if metric.status_code:
            # Add status code category for easier querying
            if 200 <= metric.status_code < 300:
                point.tag("status_category", "2xx")
            elif 300 <= metric.status_code < 400:
                point.tag("status_category", "3xx")
            elif 400 <= metric.status_code < 500:
                point.tag("status_category", "4xx")
            elif metric.status_code >= 500:
                point.tag("status_category", "5xx")
            else:
                point.tag("status_category", "other")
        
        # Add fields (actual metric values)
        point.field("latency_ms", metric.latency_ms)
        
        if metric.status_code:
            point.field("status_code", metric.status_code)
        
        if metric.client_ip:
            point.field("client_ip", metric.client_ip)
        
        if metric.error_message:
            point.field("error_message", metric.error_message)
        
        if metric.user_agent:
            point.field("user_agent", metric.user_agent)
        
        if metric.query_params:
            point.field("query_params", metric.query_params)
        
        # Add custom headers as fields
        if metric.custom_headers:
            for key, value in metric.custom_headers.items():
                point.field(f"header_{key}", value)
        
        # Add success/error flags for easier aggregation
        if metric.status_code:
            point.field("is_success", 1 if 200 <= metric.status_code < 300 else 0)
            point.field("is_error", 1 if metric.status_code >= 400 else 0)
            point.field("is_server_error", 1 if metric.status_code >= 500 else 0)
        
        return point
    
    def _process_message(self, msg) -> bool:
        """Process a single Kafka message"""
        try:
            # Parse JSON message
            value = msg.value().decode('utf-8')
            data = json.loads(value)
            
            # Validate and parse with Pydantic
            metric = ApiMetric(**data)
            
            # Convert to InfluxDB point
            point = self._convert_to_influx_point(metric)
            
            # Write to InfluxDB
            self.write_api.write(
                bucket=INFLUXDB_BUCKET,
                org=INFLUXDB_ORG,
                record=point
            )
            
            logger.debug(
                f"Processed: {metric.method} {metric.path} - "
                f"Status: {metric.status_code} - Latency: {metric.latency_ms}ms"
            )
            
            return True
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON: {e}")
            return False
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return False
    
    def run(self):
        """Main consumer loop"""
        logger.info("Starting consumer loop...")
        
        processed_count = 0
        error_count = 0
        
        try:
            while self.running:
                msg = self.consumer.poll(timeout=1.0)
                
                if msg is None:
                    continue
                
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        # End of partition, not an error
                        logger.debug(
                            f"Reached end of partition {msg.partition()} "
                            f"at offset {msg.offset()}"
                        )
                    else:
                        logger.error(f"Kafka error: {msg.error()}")
                        error_count += 1
                    continue
                
                # Process message
                success = self._process_message(msg)
                
                if success:
                    processed_count += 1
                    if processed_count % 100 == 0:
                        logger.info(f"Processed {processed_count} messages")
                else:
                    error_count += 1
                    
        except KafkaException as e:
            logger.error(f"Kafka exception: {e}")
        finally:
            self._cleanup()
            logger.info(
                f"Consumer stopped. Processed: {processed_count}, "
                f"Errors: {error_count}"
            )
    
    def _cleanup(self):
        """Clean up resources"""
        logger.info("Cleaning up resources...")
        
        try:
            self.consumer.close()
            logger.info("Kafka consumer closed")
        except Exception as e:
            logger.error(f"Error closing Kafka consumer: {e}")
        
        try:
            self.influx_client.close()
            logger.info("InfluxDB client closed")
        except Exception as e:
            logger.error(f"Error closing InfluxDB client: {e}")


def main():
    """Main entry point"""
    # Configure logging
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level=os.getenv('LOG_LEVEL', 'INFO')
    )
    
    logger.info("=" * 50)
    logger.info("API Metrics Consumer Starting")
    logger.info("=" * 50)
    logger.info(f"Kafka Broker: {KAFKA_BOOTSTRAP_SERVERS}")
    logger.info(f"Kafka Topic: {KAFKA_TOPIC}")
    logger.info(f"InfluxDB URL: {INFLUXDB_URL}")
    logger.info(f"InfluxDB Bucket: {INFLUXDB_BUCKET}")
    logger.info("=" * 50)
    
    consumer = MetricsConsumer()
    consumer.run()


if __name__ == "__main__":
    main()