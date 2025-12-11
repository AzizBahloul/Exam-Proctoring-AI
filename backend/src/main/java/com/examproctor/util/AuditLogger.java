package com.examproctor.util;

import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;

@Slf4j
@Component
public class AuditLogger {

    public void logAction(String action, String userId, Map<String, Object> details) {
        Map<String, Object> auditEntry = new HashMap<>();
        auditEntry.put("timestamp", LocalDateTime.now());
        auditEntry.put("action", action);
        auditEntry.put("userId", userId);
        auditEntry.put("details", details);
        
        log.info("AUDIT: {}", auditEntry);
    }

    public void logExamStart(String userId, String examId, String sessionId) {
        Map<String, Object> details = new HashMap<>();
        details.put("examId", examId);
        details.put("sessionId", sessionId);
        logAction("EXAM_START", userId, details);
    }

    public void logExamEnd(String userId, String examId, String sessionId) {
        Map<String, Object> details = new HashMap<>();
        details.put("examId", examId);
        details.put("sessionId", sessionId);
        logAction("EXAM_END", userId, details);
    }

    public void logIncidentReview(String reviewerId, String incidentId, String verdict) {
        Map<String, Object> details = new HashMap<>();
        details.put("incidentId", incidentId);
        details.put("verdict", verdict);
        logAction("INCIDENT_REVIEW", reviewerId, details);
    }
}
