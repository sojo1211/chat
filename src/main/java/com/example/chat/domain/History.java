package com.example.chat.domain;

import jakarta.persistence.*;
import lombok.*;
import java.util.Date;

@Entity
@Table(name = "history")
@Getter @Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class History {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(columnDefinition = "TEXT")
    private String ask;

    @Column(columnDefinition = "TEXT")
    private String answer;

    private Date askCreatedAt;
    private Date answerCreatedAt;

    // ✅ 세션 ID — 같은 대화는 같은 sessionId
    private String sessionId;
}