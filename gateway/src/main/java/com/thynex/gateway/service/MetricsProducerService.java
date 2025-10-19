package com.thynex.gateway.service;

import com.thynex.gateway.model.ApiMetric;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class MetricsProducerService {

    private final KafkaTemplate<String, ApiMetric> kafkaTemplate;
    private static final String TOPIC = "api-metrics";

    public void sendMetric(ApiMetric metric) {
        try {
            String key = metric.getPath() != null ? metric.getPath() : "unknown";

            kafkaTemplate.send(TOPIC, key, metric)
                    .whenComplete((result, ex) -> {
                        if (ex == null) {
                            log.debug("Metric sent: {} {} - Latency: {}ms",
                                    metric.getMethod(),
                                    metric.getPath(),
                                    metric.getLatencyMs()
                            );
                        } else {
                            log.error("Failed to send metric: {}", ex.getMessage());
                        }
                    });

        } catch (Exception e) {
            log.error("Error sending metric to Kafka: {}", e.getMessage(), e);
        }
    }
}