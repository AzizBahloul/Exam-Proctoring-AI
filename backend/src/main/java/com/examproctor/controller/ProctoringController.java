package com.examproctor.controller;

import com.examproctor.dto.ProctoringEventRequest;
import com.examproctor.service.ProctoringService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/proctor")
@RequiredArgsConstructor
public class ProctoringController {

    private final ProctoringService proctoringService;

    @PostMapping("/chunk")
    public ResponseEntity<Void> uploadChunk(
            @RequestParam("sessionToken") String sessionToken,
            @RequestParam("chunk") MultipartFile chunk) {
        proctoringService.handleVideoChunk(sessionToken, chunk);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/events")
    public ResponseEntity<Void> sendEvent(@RequestBody ProctoringEventRequest event) {
        proctoringService.handleEvent(event);
        return ResponseEntity.ok().build();
    }
}
