package com.examproctor.service;

import com.examproctor.dto.ProctoringEventRequest;
import com.examproctor.model.Session;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.util.HashMap;
import java.util.Map;

@Slf4j
@Service
@RequiredArgsConstructor
public class ProctoringService {

    private final RabbitTemplate rabbitTemplate;
    private final ExamService examService;
    private static final String VIDEO_CHUNK_QUEUE = "video.chunks";
    private static final String PROCTORING_EVENTS_QUEUE = "proctoring.events";

    public void handleVideoChunk(String sessionToken, MultipartFile chunk) {
        try {
            Session session = examService.getSessionByToken(sessionToken);

            Map<String, Object> message = new HashMap<>();
            message.put("sessionId", session.getSessionId().toString());
            message.put("examId", session.getExam().getId().toString());
            message.put("userId", session.getUser().getId().toString());
            message.put("timestamp", System.currentTimeMillis());
            message.put("chunkSize", chunk.getSize());
            message.put("chunkData", chunk.getBytes());

            rabbitTemplate.convertAndSend(VIDEO_CHUNK_QUEUE, message);
            
            log.info("Video chunk queued for session: {}", session.getSessionId());
        } catch (Exception e) {
            log.error("Error handling video chunk", e);
            throw new RuntimeException("Failed to process video chunk", e);
        }
    }

    public void handleEvent(ProctoringEventRequest event) {
        try {
            Session session = examService.getSessionByToken(event.getSessionToken());

            Map<String, Object> message = new HashMap<>();
            message.put("sessionId", session.getSessionId().toString());
            message.put("examId", session.getExam().getId().toString());
            message.put("userId", session.getUser().getId().toString());
            message.put("eventType", event.getEventType());
            message.put("eventData", event.getEventData());
            message.put("timestamp", System.currentTimeMillis());

            rabbitTemplate.convertAndSend(PROCTORING_EVENTS_QUEUE, message);
            
            log.info("Event queued: {} for session: {}", event.getEventType(), session.getSessionId());
        } catch (Exception e) {
            log.error("Error handling event", e);
            throw new RuntimeException("Failed to process event", e);
        }
    }
}
