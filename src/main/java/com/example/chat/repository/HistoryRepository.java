package com.example.chat.repository;

import com.example.chat.domain.History;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;

public interface HistoryRepository extends JpaRepository<History, Long> {

    // 최신순 전체 조회
    List<History> findAllByOrderByAskCreatedAtDesc();

    // 특정 세션의 대화 조회 (시간순)
    List<History> findBySessionIdOrderByAskCreatedAtAsc(String sessionId);

    // 세션별 첫 번째 질문만 가져오기 (사이드바 목록용)
    @Query("SELECT h FROM History h WHERE h.id = " +
            "(SELECT MIN(h2.id) FROM History h2 WHERE h2.sessionId = h.sessionId) " +
            "ORDER BY h.askCreatedAt DESC")
    List<History> findFirstMessagePerSession();
}