import React from 'react';

export const ReviewCard = ({
  field,
  isSelected,
  onSelectField,
  onAccept,
  onEdit,
  onReject,
  onAutoResolve
}) => {
  const confPct = Math.round(field.confidence * 100);
  const confClass = field.confidence >= 0.75 ? 'high' : field.confidence >= 0.5 ? 'mid' : 'low';
  const isCritical = !field.decision && field.confidence < 0.5;

  const displayValue = field.decision?.action === 'edit'
    ? field.decision.corrected_value
    : field.value;

  return (
    <div
      className={`field-card ${field.decision ? field.decision.action : ''} ${isCritical ? 'critical-field' : ''} ${isSelected ? 'selected' : ''}`}
      onClick={() => onSelectField(field)}
    >
      <div className="field-card-top">
        <div className="field-info">
          <div className="field-name">{field.name}</div>
          <div className={`field-value ${field.decision?.action === 'edit' ? 'edited-val' : ''}`}>
            {displayValue}
          </div>
        </div>
        <div className="field-right">
          <span className={`conf-badge ${confClass}`}>{confPct}%</span>
          {field.conflict && (
            <span className="conflict-chip">⚠️ Conflict</span>
          )}
          {!field.decision && (field.conflict || field.confidence < 0.75) && (
            <button
              className="btn-autofix"
              onClick={(e) => {
                e.stopPropagation();
                onAutoResolve(field.id);
              }}
            >
              🪄 Auto-Resolve
            </button>
          )}
        </div>
      </div>

      <div className="field-card-bar">
        <div className="conf-track">
          <div className={`conf-fill ${confClass}`} style={{ width: `${confPct}%` }} />
        </div>
      </div>

      <div className="field-card-sources">
        {field.sources?.map((s, idx) => (
          <span key={idx} className="source-chip">
            📄 {s.doc} ({s.loc})
          </span>
        ))}
      </div>

      <div className="field-card-actions">
        {field.decision ? (
          <div className={`status-banner ${field.decision.action}`}>
            {field.decision.action === 'accept' && '✓ Accepted'}
            {field.decision.action === 'reject' && '✕ Rejected'}
            {field.decision.action === 'edit' && `✎ Corrected → ${field.decision.corrected_value}`}
          </div>
        ) : (
          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              className="btn btn-success action-accept"
              onClick={(e) => { e.stopPropagation(); onAccept(field.id); }}
            >
              Accept
            </button>
            <button
              className="btn btn-warning action-edit"
              onClick={(e) => { e.stopPropagation(); onEdit(field); }}
            >
              Edit
            </button>
            <button
              className="btn btn-danger action-reject"
              onClick={(e) => { e.stopPropagation(); onReject(field.id); }}
            >
              Reject
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
