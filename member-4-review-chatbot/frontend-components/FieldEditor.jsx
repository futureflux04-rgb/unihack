import React, { useState } from 'react';

export const FieldEditor = ({ field, isOpen, onClose, onSave }) => {
  const [correctedValue, setCorrectedValue] = useState(field?.value || '');
  const [reason, setReason] = useState('');

  if (!isOpen || !field) return null;

  const handleSave = () => {
    if (!correctedValue.trim()) return;
    onSave(field.id, correctedValue.trim(), reason.trim());
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>Edit Field: {field.name}</h3>
          <button className="icon-btn" onClick={onClose}>✕</button>
        </div>
        <div className="modal-body">
          <div className="modal-field">
            <label>Original AI-Extracted Value</label>
            <div className="original-value">{field.value}</div>
          </div>
          <div className="modal-field">
            <label>Corrected Value *</label>
            <input
              type="text"
              id="modal-input"
              value={correctedValue}
              onChange={(e) => setCorrectedValue(e.target.value)}
              placeholder="Enter accurate canonical value..."
              autoFocus
            />
          </div>
          <div className="modal-field">
            <label>Reason for correction (sent to Active Learning pipeline)</label>
            <textarea
              rows="2"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="e.g. Abbreviation expanded / Authoritative drawing used..."
            />
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={handleSave}>
            Save Correction & Log Telemetry
          </button>
        </div>
      </div>
    </div>
  );
};
