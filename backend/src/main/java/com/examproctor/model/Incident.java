package com.examproctor.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.Map;
import java.util.UUID;

@Entity
@Table(name = "incidents")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Incident {
    
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;
    
    @Column(name = "session_id", nullable = false)
    private UUID sessionId;
    
    @Column(name = "exam_id", nullable = false)
    private UUID examId;
    
    @Column(name = "user_id", nullable = false)
    private UUID userId;
    
    @Column(nullable = false)
    private LocalDateTime timestamp;
    
    @JdbcTypeCode(SqlTypes.JSON)
    @Column(columnDefinition = "jsonb", nullable = false)
    private Map<String, Object> detectors;
    
    @Column(precision = 5, scale = 4)
    private BigDecimal confidence;
    
    @Column(name = "clip_s3_key", length = 500)
    private String clipS3Key;
    
    @Column(columnDefinition = "TEXT")
    private String summary;
    
    @ManyToOne
    @JoinColumn(name = "reviewer_id")
    private User reviewer;
    
    @Enumerated(EnumType.STRING)
    @Column(name = "reviewer_status")
    private ReviewerStatus reviewerStatus;
    
    @Column(name = "reviewed_at")
    private LocalDateTime reviewedAt;
    
    @Column(name = "created_at")
    private LocalDateTime createdAt;
    
    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (reviewerStatus == null) {
            reviewerStatus = ReviewerStatus.PENDING;
        }
    }
    
    public enum ReviewerStatus {
        PENDING, APPROVED, FLAGGED, DISMISSED
    }
}
