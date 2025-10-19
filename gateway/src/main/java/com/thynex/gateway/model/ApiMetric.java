package com.thynex.gateway.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ApiMetric {

    @JsonProperty("requestId")
    private String requestId;

    @JsonProperty("method")
    private String method;

    @JsonProperty("path")
    private String path;

    @JsonProperty("queryParams")
    private String queryParams;

    @JsonProperty("statusCode")
    private Integer statusCode;

    @JsonProperty("latencyMs")
    private Long latencyMs;

    @JsonProperty("timestamp")
    private Long timestamp;  // Unix timestamp in milliseconds

    @JsonProperty("clientId")
    private String clientId;

    @JsonProperty("client_ip")
    private String clientIp;

    @JsonProperty("userAgent")
    private String userAgent;

    @JsonProperty("targetUri")
    private String targetUri;

    @JsonProperty("errorMessage")
    private String errorMessage;
}