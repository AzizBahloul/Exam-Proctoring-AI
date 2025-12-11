package com.examproctor.dto;

import lombok.Data;
import java.util.Map;

@Data
public class ProctoringEventRequest {
    private String sessionToken;
    private String eventType;
    private Map<String, Object> eventData;
}
