package com.example.chat.service;

import com.example.chat.domain.History;
import com.example.chat.repository.HistoryRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.Date;
import java.util.List;

@Service
@RequiredArgsConstructor
public class HistoryService {

    private final HistoryRepository historyRepository;

    // ✅ 질문 처리 + sessionId 포함 저장
    public String askToPython(String ask, String sessionId) throws IOException, InterruptedException {

        Date askTime = new Date();

        ProcessBuilder processBuilder = new ProcessBuilder(
                "C:\\project\\chat_project\\ohsungjun_chat\\venv\\Scripts\\python.exe",
                "C:\\project\\chat_project\\ohsungjun_chat\\script.py",
                ask
        );
        processBuilder.redirectError(ProcessBuilder.Redirect.DISCARD);
        Process process = processBuilder.start();

        BufferedReader reader = new BufferedReader(
                new InputStreamReader(process.getInputStream(), "UTF-8")
        );
        StringBuilder result = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) {
            result.append(line).append("\n");
        }

        int exitCode = process.waitFor();
        if (exitCode != 0) {
            throw new RuntimeException("Python script failed with exit code " + exitCode);
        }

        String answer = result.toString().trim();
        Date answerTime = new Date();

        // ✅ sessionId 포함해서 저장
        History history = History.builder()
                .ask(ask)
                .answer(answer)
                .askCreatedAt(askTime)
                .answerCreatedAt(answerTime)
                .sessionId(sessionId)
                .build();
        historyRepository.save(history);

        return answer;
    }

    // ✅ 사이드바용 — 세션별 첫 질문 목록
    public List<History> getSessionList() {
        return historyRepository.findFirstMessagePerSession();
    }

    // ✅ 특정 세션의 전체 대화 조회
    public List<History> getSessionMessages(String sessionId) {
        return historyRepository.findBySessionIdOrderByAskCreatedAtAsc(sessionId);
    }

    // ✅ 세션 전체 삭제
    public void deleteSession(String sessionId) {
        List<History> list = historyRepository.findBySessionIdOrderByAskCreatedAtAsc(sessionId);
        historyRepository.deleteAll(list);
    }
}