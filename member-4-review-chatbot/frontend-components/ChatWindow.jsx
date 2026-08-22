import React, { useState, useEffect, useRef } from 'react';
import { ChatMessage } from './ChatMessage';

export const ChatWindow = ({
  activeProduct,
  activeField,
  onNavigateToField,
  apiBaseUrl = 'http://localhost:8000'
}) => {
  const [mode, setMode] = useState('qa'); // 'qa' or 'reviewer'
  const [messages, setMessages] = useState([
    {
      role: 'ai',
      text: "Hello! I'm <strong>CatalogIQ Assistant</strong>. I can answer questions about your product catalog or guide your human validation review decisions.",
      citations: []
    }
  ]);
  const [inputQuery, setInputQuery] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetchSuggestions();
  }, [mode]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const fetchSuggestions = async () => {
    try {
      const res = await fetch(`${apiBaseUrl}/api/chat/suggestions?mode=${mode}`);
      const data = await res.json();
      setSuggestions(data.suggestions || []);
    } catch (err) {
      console.error(err);
    }
  };

  const sendMessage = async (overrideText) => {
    const text = (overrideText || inputQuery).trim();
    if (!text || isTyping) return;

    setInputQuery('');
    const userMsg = { role: 'user', text, citations: [] };
    setMessages((prev) => [...prev, userMsg]);
    setIsTyping(true);

    try {
      const res = await fetch(`${apiBaseUrl}/api/chat/completions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: text,
          mode,
          active_product: activeProduct,
          active_field: activeField,
          history: messages.slice(-8).map((m) => ({
            role: m.role === 'ai' ? 'assistant' : 'user',
            content: m.text
          }))
        })
      });

      const json = await res.json();
      const aiData = json.data;

      setMessages((prev) => [
        ...prev,
        {
          role: 'ai',
          text: aiData.text,
          citations: aiData.citations || []
        }
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'ai',
          text: "I encountered an error communicating with the RAG backend service.",
          citations: []
        }
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="chat-layout">
      {/* Sidebar */}
      <aside className="chat-sidebar">
        <div>
          <h4>Mode</h4>
          <div className="mode-selector">
            <button
              className={`mode-btn ${mode === 'qa' ? 'active' : ''}`}
              onClick={() => setMode('qa')}
            >
              🔍 Catalog Q&A
            </button>
            <button
              className={`mode-btn ${mode === 'reviewer' ? 'active' : ''}`}
              onClick={() => setMode('reviewer')}
            >
              🛠️ Reviewer Assistant
            </button>
          </div>
        </div>

        {mode === 'reviewer' && activeProduct && (
          <div className="chat-context">
            <h4>Active Context</h4>
            <div className="context-card">
              <strong>{activeProduct.name}</strong> ({activeProduct.sku})
              {activeField && <div style={{ fontSize: '11px', color: 'var(--clr-text-2)', marginTop: '4px' }}>Inspecting: {activeField.name}</div>}
            </div>
          </div>
        )}

        <div className="suggested-section">
          <h4>Suggested Questions</h4>
          <div className="suggested-list">
            {suggestions.map((s, idx) => (
              <button
                key={idx}
                className="suggestion-chip"
                onClick={() => sendMessage(s)}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <div className="chat-main">
        <div className="chat-header">
          <div className="chat-header-info">
            <h3>{mode === 'qa' ? 'Catalog Q&A' : 'Reviewer Assistant'}</h3>
            <span className="groq-badge"><span className="groq-dot" />Groq Live (70B)</span>
          </div>
          <button
            className="icon-btn"
            onClick={() => setMessages([{ role: 'ai', text: "Chat history cleared.", citations: [] }])}
            title="Clear chat history"
          >
            🗑️
          </button>
        </div>

        <div className="chat-messages">
          {messages.map((m, idx) => (
            <ChatMessage
              key={idx}
              msg={m}
              onCitationClick={(cit) => onNavigateToField(cit.product_id, cit.field_id)}
            />
          ))}
          {isTyping && <div className="typing-indicator"><span>AI is thinking & searching RAG...</span></div>}
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-area">
          <div className="chat-input-wrapper">
            <input
              type="text"
              id="chat-input"
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
              placeholder={mode === 'qa' ? "Ask about any product or specification..." : "Ask why a field was flagged or how to resolve a conflict..."}
            />
            <button className="send-btn" onClick={() => sendMessage()} disabled={!inputQuery.trim() || isTyping}>
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
