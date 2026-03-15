// src/App.jsx
import { useState, useRef, useEffect } from "react";
import "./App.css";

const API = "http://localhost:8080";

const newSessionId = () =>
  Date.now().toString(36) + Math.random().toString(36).slice(2);

const SUGGESTIONS = [
  { icon: "💹", title: "주가 조회",  desc: "삼성전자 현재가" },
  { icon: "📰", title: "뉴스 분석",  desc: "삼성전자 왜 떨어졌어?" },
  { icon: "📊", title: "재무제표",   desc: "삼성전자 재무제표 보여줘" },
  { icon: "🌐", title: "시장 지수",  desc: "코스피 지수 알려줘" },
];

function fmt(d) {
  return new Date(d).toLocaleTimeString("ko-KR", { hour: "2-digit", minute: "2-digit" });
}
function dateLabel(d) {
  const date = new Date(d);
  const diff = Math.floor((new Date() - date) / 86400000);
  if (diff === 0) return "오늘";
  if (diff === 1) return "어제";
  if (diff < 7)  return `${diff}일 전`;
  return date.toLocaleDateString("ko-KR", { month: "long", day: "numeric" });
}
function groupByDate(list) {
  const g = {};
  list.forEach(h => {
    const l = dateLabel(h.askCreatedAt);
    if (!g[l]) g[l] = [];
    g[l].push(h);
  });
  return g;
}

export default function App() {
  const [msgs, setMsgs]           = useState([]);
  const [input, setInput]         = useState("");
  const [loading, setLoading]     = useState(false);
  const [sessions, setSessions]   = useState([]);
  const [sessionId, setSessionId] = useState(newSessionId);
  const [activeSession, setActiveSession] = useState(null);
  const [sideOpen, setSideOpen]   = useState(false); // 모바일 사이드바
  const bottomRef   = useRef(null);
  const textareaRef = useRef(null);

  const loadSessions = async () => {
    try {
      const res  = await fetch(`${API}/sessions`);
      const data = await res.json();
      setSessions(data);
    } catch {}
  };

  useEffect(() => { loadSessions(); }, []);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs, loading]);
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = Math.min(textareaRef.current.scrollHeight, 200) + "px";
    }
  }, [input]);

  const openSession = async (sid) => {
    try {
      setActiveSession(sid);
      setSideOpen(false);
      const res  = await fetch(`${API}/sessions/${sid}`);
      const data = await res.json();
      setMsgs(data.flatMap(h => [
        { id: `q-${h.id}`, role: "user", text: h.ask,    time: h.askCreatedAt },
        { id: `a-${h.id}`, role: "bot",  text: h.answer, time: h.answerCreatedAt },
      ]));
      setSessionId(sid);
    } catch {}
  };

  const deleteSession = async (e, sid) => {
    e.stopPropagation();
    try {
      await fetch(`${API}/sessions/${sid}`, { method: "DELETE" });
      setSessions(p => p.filter(s => s.sessionId !== sid));
      if (activeSession === sid) { setMsgs([]); setActiveSession(null); setSessionId(newSessionId()); }
    } catch { alert("삭제 실패"); }
  };

  const startNewChat = () => {
    setMsgs([]); setActiveSession(null); setSessionId(newSessionId()); setSideOpen(false);
  };

  const send = async (text) => {
    const q = (text ?? input).trim();
    if (!q || loading) return;
    setMsgs(p => [...p, { id: Date.now(), role: "user", text: q, time: new Date() }]);
    setInput("");
    setLoading(true);
    try {
      const res  = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q, sessionId }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setMsgs(p => [...p, { id: Date.now()+1, role: "bot", text: data.answer ?? "답변 없음", time: new Date() }]);
      await loadSessions();
      setActiveSession(sessionId);
    } catch (e) {
      setMsgs(p => [...p, { id: Date.now()+1, role: "bot", text: `⚠️ 서버 오류: ${e.message}`, time: new Date() }]);
    } finally {
      setLoading(false);
      setTimeout(() => textareaRef.current?.focus(), 50);
    }
  };

  const isEmpty = msgs.length === 0;
  const grouped = groupByDate(sessions);

  return (
    <div className="layout">

      {/* 모바일 오버레이 */}
      {sideOpen && <div className="overlay" onClick={() => setSideOpen(false)} />}

      {/* 사이드바 */}
      <aside className={`sidebar ${sideOpen ? "sidebar-open" : ""}`}>
        <div className="sidebar-logo">
          <span className="logo-icon">📈</span>
          <span className="logo-text">FinBot AI</span>
        </div>
        <button className="new-chat-btn" onClick={startNewChat}>
          <span>＋</span> 새 대화
        </button>
        <div className="history-list">
          {sessions.length === 0 && <div className="history-empty">대화 기록이 없습니다</div>}
          {Object.entries(grouped).map(([label, items]) => (
            <div key={label}>
              <div className="history-date-label">{label}</div>
              {items.map(h => (
                <div
                  key={h.sessionId}
                  className={`history-item ${activeSession === h.sessionId ? "history-item-active" : ""}`}
                  onClick={() => openSession(h.sessionId)}
                >
                  <span className="history-text">
                    {h.ask.length > 22 ? h.ask.slice(0, 22) + "…" : h.ask}
                  </span>
                  <button className="history-del" onClick={e => deleteSession(e, h.sessionId)}>✕</button>
                </div>
              ))}
            </div>
          ))}
        </div>
        <div className="sidebar-footer">
          <div className="footer-name">용인대학교 AI학부</div>
          <div className="footer-sub">22학번 오성준</div>
        </div>
      </aside>

      {/* 메인 */}
      <main className="main">

        {/* 상단 헤더 (모바일 햄버거) */}
        <div className="topbar">
          <button className="hamburger" onClick={() => setSideOpen(!sideOpen)}>☰</button>
          <span className="topbar-title">FinBot AI</span>
          <button className="topbar-new" onClick={startNewChat}>＋</button>
        </div>

        {isEmpty && (
          <div className="welcome">
            <div className="welcome-icon">📈</div>
            <h1 className="welcome-title">AI 투자 챗봇</h1>
            <p className="welcome-sub">주식 · 지수 · 뉴스 · 재무제표를 실시간으로 분석해드립니다</p>
            <div className="suggestions">
              {SUGGESTIONS.map(s => (
                <button key={s.title} className="suggestion-card" onClick={() => send(s.desc)}>
                  <span className="suggestion-icon">{s.icon}</span>
                  <div className="suggestion-title">{s.title}</div>
                  <div className="suggestion-desc">{s.desc}</div>
                </button>
              ))}
            </div>
          </div>
        )}

        {!isEmpty && (
          <div className="msg-area">
            {msgs.map(m => <MsgRow key={m.id} m={m} />)}
            {loading && (
              <div className="msg-row anim">
                <div className="bot-ava">📈</div>
                <div className="msg-content">
                  <div className="bot-name">FinBot AI <span className="msg-time">응답 중...</span></div>
                  <div className="msg-text"><Dots /></div>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        )}

        <div className="input-zone">
          <div className="input-box">
            <textarea
              ref={textareaRef}
              className="input-ta"
              value={input}
              rows={1}
              placeholder="메시지를 입력하세요..."
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }}
            />
            <button className="send-btn" disabled={!input.trim() || loading} onClick={() => send()}>
              {loading ? <span className="spinner" /> : "↑"}
            </button>
          </div>
          <div className="input-hint">교육용 비영리 챗봇 · 투자 권유 불가 · Enter로 전송</div>
        </div>
      </main>
    </div>
  );
}

function MsgRow({ m }) {
  const bot = m.role === "bot";
  return (
    <div className={`msg-row anim ${bot ? "msg-bot" : "msg-user"}`}>
      {bot ? (
        <>
          <div className="bot-ava">📈</div>
          <div className="msg-content">
            <div className="bot-name">FinBot AI <span className="msg-time">{fmt(m.time)}</span></div>
            <div className="msg-text">
              {m.text.split("\n").map((l, i, a) => <span key={i}>{l}{i < a.length-1 && <br />}</span>)}
            </div>
          </div>
        </>
      ) : (
        <>
          <div className="msg-content user-content">
            <div className="user-text">
              {m.text.split("\n").map((l, i, a) => <span key={i}>{l}{i < a.length-1 && <br />}</span>)}
            </div>
            <div className="user-time">{fmt(m.time)}</div>
          </div>
          <div className="user-ava">나</div>
        </>
      )}
    </div>
  );
}

function Dots() {
  return (
    <div className="dots">
      {[0,1,2].map(i => <span key={i} className="dot" style={{ animationDelay: `${i*0.18}s` }} />)}
    </div>
  );
}
