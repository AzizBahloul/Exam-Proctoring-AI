package com.examproctor.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import java.util.UUID;

@Data
@AllArgsConstructor
public class ExamStartResponse {
    private UUID sessionId;
    private String sessionToken;
    private String uploadUrl;
}
