package com.examproctor.dto;

import lombok.Data;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.Map;
import java.util.UUID;

@Data
public class IncidentDto {
    private UUID id;
    private UUID sessionId;
    private UUID examId;
    private UUID userId;
    private LocalDateTime timestamp;
    private Map<String, Object> detectors;
    private BigDecimal confidence;
    private String clipUrl;
    private String summary;
    private String reviewerStatus;
    private LocalDateTime reviewedAt;
}
