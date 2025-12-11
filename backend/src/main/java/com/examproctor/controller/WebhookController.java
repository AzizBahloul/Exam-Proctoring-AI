package com.examproctor.controller;

import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/webhook")
public class WebhookController {

    @PostMapping("/n8n")
    public ResponseEntity<Void> handleN8nWebhook(@RequestBody Map<String, Object> payload) {
        log.info("Received n8n webhook: {}", payload);
        // Process webhook from n8n
        return ResponseEntity.ok().build();
    }

    @PostMapping("/incident")
    public ResponseEntity<Void> handleIncidentWebhook(@RequestBody Map<String, Object> payload) {
        log.info("Received incident webhook: {}", payload);
        // Process incident creation from AI service
        return ResponseEntity.ok().build();
    }
}
