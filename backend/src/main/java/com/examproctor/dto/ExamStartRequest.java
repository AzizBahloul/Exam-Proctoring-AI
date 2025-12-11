package com.examproctor.dto;

import lombok.Data;
import java.util.UUID;

@Data
public class ExamStartRequest {
    private UUID examId;
    private boolean consentGiven;
}
