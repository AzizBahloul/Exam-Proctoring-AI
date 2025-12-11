package com.examproctor.repository;

import com.examproctor.model.Incident;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.UUID;

@Repository
public interface IncidentRepository extends JpaRepository<Incident, UUID> {
    List<Incident> findBySessionIdOrderByTimestampDesc(UUID sessionId);
    List<Incident> findByExamIdOrderByTimestampDesc(UUID examId);
    List<Incident> findByReviewerStatusOrderByTimestampDesc(Incident.ReviewerStatus status);
}
