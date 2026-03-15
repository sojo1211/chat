package com.example.chat.dto;

import lombok.Getter;
import lombok.Setter;

@Getter @Setter
public class ChatResponseDto {
    private String question;
    private String answer;     // ✅ 추가
    private String sessionId;
}