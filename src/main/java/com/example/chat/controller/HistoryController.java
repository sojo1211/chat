package com.example.chat.controller;

import com.example.chat.domain.History;
import com.example.chat.dto.ChatRequestDto;
import com.example.chat.dto.ChatResponseDto;
import com.example.chat.service.HistoryService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequiredArgsConstructor
public class HistoryController {

    private final HistoryService historyService;

    // ✅ 질문 처리 (sessionId 포함)
    @PostMapping("/ask")
    public ResponseEntity<?> ask(@RequestBody ChatRequestDto request) {
        try {
            String answer = historyService.askToPython(
                    request.getQuestion(),
                    request.getSessionId()   // ← sessionId 추가
            );
            ChatResponseDto response = new ChatResponseDto();
            response.setQuestion(request.getQuestion());
            response.setAnswer(answer);
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body("오류: " + e.getMessage());
        }
    }

    // ✅ 사이드바용 — 세션 목록 (각 세션의 첫 질문)
    @GetMapping("/sessions")
    public ResponseEntity<List<History>> getSessions() {
        return ResponseEntity.ok(historyService.getSessionList());
    }

    // ✅ 특정 세션의 전체 대화 조회
    @GetMapping("/sessions/{sessionId}")
    public ResponseEntity<List<History>> getSession(@PathVariable String sessionId) {
        return ResponseEntity.ok(historyService.getSessionMessages(sessionId));
    }

    // ✅ 세션 삭제
    @DeleteMapping("/sessions/{sessionId}")
    public ResponseEntity<?> deleteSession(@PathVariable String sessionId) {
        historyService.deleteSession(sessionId);
        return ResponseEntity.ok().build();
    }
}