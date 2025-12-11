package com.examproctor.service;

import com.examproctor.dto.IncidentDto;
import com.examproctor.model.Incident;
import com.examproctor.model.User;
import com.examproctor.repository.IncidentRepository;
import com.examproctor.util.AuditLogger;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class IncidentService {

    private final IncidentRepository incidentRepository;
    private final UserService userService;
    private final AuditLogger auditLogger;

    @Transactional
    public Incident createIncident(UUID sessionId, UUID examId, UUID userId,
                                   Map<String, Object> detectors, BigDecimal confidence,
                                   String clipS3Key, String summary) {
        Incident incident = new Incident();
        incident.setSessionId(sessionId);
        incident.setExamId(examId);
        incident.setUserId(userId);
        incident.setTimestamp(LocalDateTime.now());
        incident.setDetectors(detectors);
        incident.setConfidence(confidence);
        incident.setClipS3Key(clipS3Key);
        incident.setSummary(summary);

        return incidentRepository.save(incident);
    }

    public List<IncidentDto> getIncidentsByStatus(String status) {
        Incident.ReviewerStatus reviewerStatus = Incident.ReviewerStatus.valueOf(status.toUpperCase());
        return incidentRepository.findByReviewerStatusOrderByTimestampDesc(reviewerStatus)
                .stream()
                .map(this::toDto)
                .collect(Collectors.toList());
    }

    public List<IncidentDto> getIncidentsByExam(UUID examId) {
        return incidentRepository.findByExamIdOrderByTimestampDesc(examId)
                .stream()
                .map(this::toDto)
                .collect(Collectors.toList());
    }

    @Transactional
    public void reviewIncident(UUID incidentId, String verdict, String reviewerEmail) {
        Incident incident = incidentRepository.findById(incidentId)
                .orElseThrow(() -> new RuntimeException("Incident not found"));

        User reviewer = userService.findByEmail(reviewerEmail);

        incident.setReviewer(reviewer);
        incident.setReviewerStatus(Incident.ReviewerStatus.valueOf(verdict.toUpperCase()));
        incident.setReviewedAt(LocalDateTime.now());

        incidentRepository.save(incident);

        auditLogger.logIncidentReview(
                reviewer.getId().toString(),
                incident.getId().toString(),
                verdict
        );
    }

    private IncidentDto toDto(Incident incident) {
        IncidentDto dto = new IncidentDto();
        dto.setId(incident.getId());
        dto.setSessionId(incident.getSessionId());
        dto.setExamId(incident.getExamId());
        dto.setUserId(incident.getUserId());
        dto.setTimestamp(incident.getTimestamp());
        dto.setDetectors(incident.getDetectors());
        dto.setConfidence(incident.getConfidence());
        dto.setSummary(incident.getSummary());
        dto.setReviewerStatus(incident.getReviewerStatus() != null ? incident.getReviewerStatus().name() : null);
        dto.setReviewedAt(incident.getReviewedAt());
        // Generate presigned URL for clip if needed
        if (incident.getClipS3Key() != null) {
            dto.setClipUrl("/api/admin/incidents/" + incident.getId() + "/clip");
        }
        return dto;
    }
}
