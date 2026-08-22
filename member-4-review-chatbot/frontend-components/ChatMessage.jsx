import React from 'react';
import { SourceCitation } from './SourceCitation';

export const ChatMessage = ({ msg, onCitationClick }) => {
  const isAI = msg.role === 'ai' || msg.role === 'assistant';

  return (
    <div className={`msg-row ${isAI ? 'ai' : 'user'}`}>
      <div className={`msg-avatar ${isAI ? 'ai' : 'user'}`}>
        {isAI ? '🤖' : 'Me'}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', maxWidth: '75%' }}>
        <div className={`msg-bubble ${isAI ? 'ai' : 'user'}`}>
          <div dangerouslySetInnerHTML={{ __html: msg.text }} />
        </div>
        <div className="msg-meta">
          <span className="msg-time">{msg.time || new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
          {msg.citations?.map((c, i) => (
            <SourceCitation key={i} citation={c} onClick={onCitationClick} />
          ))}
        </div>
      </div>
    </div>
  );
};
