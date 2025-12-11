package com.examproctor.controller;

import com.examproctor.dto.ExamStartRequest;
import com.examproctor.dto.ExamStartResponse;
import com.examproctor.service.ExamService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/exams")
@RequiredArgsConstructor
public class ExamController {

    private final ExamService examService;

    @PostMapping("/start")
    public ResponseEntity<ExamStartResponse> startExam(
            @RequestBody ExamStartRequest request,
            Authentication authentication) {
        String userEmail = authentication.getName();
        return ResponseEntity.ok(examService.startExam(request, userEmail));
    }

    @PostMapping("/stop")
    public ResponseEntity<Void> stopExam(
            @RequestParam String sessionToken,
            Authentication authentication) {
        String userEmail = authentication.getName();
        examService.stopExam(sessionToken, userEmail);
        return ResponseEntity.ok().build();
    }
}
