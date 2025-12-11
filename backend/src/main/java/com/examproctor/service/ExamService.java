package com.examproctor.service;

import com.examproctor.dto.ExamStartRequest;
import com.examproctor.dto.ExamStartResponse;
import com.examproctor.model.Exam;
import com.examproctor.model.Session;
import com.examproctor.model.User;
import com.examproctor.repository.ExamRepository;
import com.examproctor.repository.SessionRepository;
import com.examproctor.util.AuditLogger;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class ExamService {

    private final ExamRepository examRepository;
    private final SessionRepository sessionRepository;
    private final UserService userService;
    private final AuditLogger auditLogger;

    @Transactional
    public ExamStartResponse startExam(ExamStartRequest request, String userEmail) {
        if (!request.isConsentGiven()) {
            throw new RuntimeException("Consent must be given to start exam");
        }

        User user = userService.findByEmail(userEmail);
        
        // Record consent
        if (user.getConsentGiven() == null) {
            userService.giveConsent(userEmail);
        }

        Exam exam = examRepository.findById(request.getExamId())
                .orElseThrow(() -> new RuntimeException("Exam not found"));

        // Create session
        Session session = new Session();
        session.setExam(exam);
        session.setUser(user);
        session.setStartTime(LocalDateTime.now());
        session.setSessionToken(UUID.randomUUID().toString());
        session.setStatus(Session.SessionStatus.ACTIVE);

        session = sessionRepository.save(session);

        auditLogger.logExamStart(user.getId().toString(), exam.getId().toString(), session.getSessionId().toString());

        return new ExamStartResponse(
                session.getSessionId(),
                session.getSessionToken(),
                "/api/proctor/chunk"
        );
    }

    @Transactional
    public void stopExam(String sessionToken, String userEmail) {
        Session session = sessionRepository.findBySessionToken(sessionToken)
                .orElseThrow(() -> new RuntimeException("Session not found"));

        User user = userService.findByEmail(userEmail);

        if (!session.getUser().getId().equals(user.getId())) {
            throw new RuntimeException("Unauthorized");
        }

        session.setEndTime(LocalDateTime.now());
        session.setStatus(Session.SessionStatus.COMPLETED);
        sessionRepository.save(session);

        auditLogger.logExamEnd(
                user.getId().toString(),
                session.getExam().getId().toString(),
                session.getSessionId().toString()
        );
    }

    public Session getSessionByToken(String sessionToken) {
        return sessionRepository.findBySessionToken(sessionToken)
                .orElseThrow(() -> new RuntimeException("Session not found"));
    }
}
