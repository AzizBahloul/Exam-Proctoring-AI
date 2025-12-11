package com.examproctor.controller;

import com.examproctor.dto.IncidentDto;
import com.examproctor.service.IncidentService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/admin")
@RequiredArgsConstructor
public class AdminController {

    private final IncidentService incidentService;

    @GetMapping("/incidents")
    public ResponseEntity<List<IncidentDto>> getIncidents(
            @RequestParam(required = false) String status,
            @RequestParam(required = false) UUID examId) {
        if (status != null) {
            return ResponseEntity.ok(incidentService.getIncidentsByStatus(status));
        } else if (examId != null) {
            return ResponseEntity.ok(incidentService.getIncidentsByExam(examId));
        }
        return ResponseEntity.badRequest().build();
    }

    @PostMapping("/incidents/{id}/review")
    public ResponseEntity<Void> reviewIncident(
            @PathVariable UUID id,
            @RequestParam String verdict,
            Authentication authentication) {
        String reviewerEmail = authentication.getName();
        incidentService.reviewIncident(id, verdict, reviewerEmail);
        return ResponseEntity.ok().build();
    }

    @GetMapping("/incidents/{id}/clip")
    public ResponseEntity<String> getClipUrl(@PathVariable UUID id) {
        // Return presigned S3 URL for the clip
        return ResponseEntity.ok("https://presigned-url.s3.amazonaws.com/clip");
    }
}
