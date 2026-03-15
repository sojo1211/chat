package com.example.chat.dto;

import lombok.Data;

@Data
public class ChatRequestDto {
    private String question;
    private String sessionId;  // ✅ 추가
}