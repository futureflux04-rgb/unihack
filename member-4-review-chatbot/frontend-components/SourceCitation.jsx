import React from 'react';

export const SourceCitation = ({ citation, onClick }) => {
  return (
    <span
      className="citation-chip"
      onClick={() => onClick(citation)}
      title={`Click to inspect evidence in ${citation.product_name}`}
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="11" height="11">
        <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
        <polyline points="14 2 14 8 20 8"/>
      </svg>
      {citation.label}
    </span>
  );
};
