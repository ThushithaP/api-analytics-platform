package com.thynex.gateway.filter;

import com.thynex.gateway.model.ApiMetric;
import com.thynex.gateway.service.MetricsProducerService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.cloud.gateway.filter.GatewayFilterChain;
import org.springframework.cloud.gateway.filter.GlobalFilter;
import org.springframework.core.Ordered;
import org.springframework.http.HttpHeaders;
import org.springframework.http.server.reactive.ServerHttpRequest;
import org.springframework.http.server.reactive.ServerHttpResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;

import java.util.UUID;

@Slf4j
@Component
@RequiredArgsConstructor
public class MetricsGlobalFilter implements GlobalFilter, Ordered {

    private static final String START_TIME_ATTR = "startTime";
    private static final String REQUEST_ID_ATTR = "requestId";

    private final MetricsProducerService metricsProducerService;

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        long startTime = System.currentTimeMillis();
        String requestId = UUID.randomUUID().toString();

        exchange.getAttributes().put(START_TIME_ATTR, startTime);
        exchange.getAttributes().put(REQUEST_ID_ATTR, requestId);

        ServerHttpRequest request = exchange.getRequest();

        log.debug("Incoming request: {} {} [{}]",
                request.getMethod(),
                request.getPath(),
                requestId
        );

        return chain.filter(exchange)
                .doFinally(signalType -> {
                    Long startTimeAttr = exchange.getAttribute(START_TIME_ATTR);
                    long latency = System.currentTimeMillis() - (startTimeAttr != null ? startTimeAttr : startTime);

                    ApiMetric metric = buildMetric(exchange, requestId, latency);
                    metricsProducerService.sendMetric(metric);

                    log.debug("Request completed: {} {} - Status: {} - Latency: {}ms [{}]",
                            request.getMethod(),
                            request.getPath(),
                            metric.getStatusCode(),
                            latency,
                            requestId
                    );
                });
    }

    private ApiMetric buildMetric(ServerWebExchange exchange, String requestId, long latency) {
        ServerHttpRequest request = exchange.getRequest();
        ServerHttpResponse response = exchange.getResponse();

        String clientIp = extractClientIp(request);
        String clientId = extractClientId(request.getHeaders());

        return ApiMetric.builder()
                .requestId(requestId)
                .method(request.getMethod().name())
                .path(request.getPath().value())
                .queryParams(request.getURI().getQuery())
                .statusCode(response.getStatusCode() != null ? response.getStatusCode().value() : null)
                .latencyMs(latency)
                .timestamp(System.currentTimeMillis())  // Unix timestamp in milliseconds
                .clientId(clientId)
                .clientIp(clientIp)
                .userAgent(request.getHeaders().getFirst(HttpHeaders.USER_AGENT))
                .targetUri(request.getURI().toString())
                .errorMessage(response.getStatusCode() != null && response.getStatusCode().isError()
                        ? "HTTP " + response.getStatusCode().value()
                        : null)
                .build();
    }

    private String extractClientIp(ServerHttpRequest request) {
        String ip = request.getHeaders().getFirst("X-Forwarded-For");
        if (ip == null || ip.isEmpty()) {
            ip = request.getHeaders().getFirst("X-Real-IP");
        }
        if (ip == null || ip.isEmpty()) {
            ip = request.getRemoteAddress() != null
                    ? request.getRemoteAddress().getAddress().getHostAddress()
                    : "unknown";
        }
        if (ip != null && ip.contains(",")) {
            ip = ip.split(",")[0].trim();
        }
        return ip;
    }

    private String extractClientId(HttpHeaders headers) {
        String apiKey = headers.getFirst("X-API-Key");
        if (apiKey != null && !apiKey.isEmpty()) {
            return apiKey.length() > 8 ? apiKey.substring(0, 8) : apiKey;
        }

        String clientId = headers.getFirst("X-Client-ID");
        if (clientId != null && !clientId.isEmpty()) {
            return clientId;
        }

        return "anonymous";
    }

    @Override
    public int getOrder() {
        return Ordered.HIGHEST_PRECEDENCE + 1;
    }
}