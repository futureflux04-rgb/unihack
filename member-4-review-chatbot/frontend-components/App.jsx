import React, { useState, useEffect } from 'react';
import { ReviewQueue } from './ReviewQueue';
import { ReviewCard } from './ReviewCard';
import { FieldEditor } from './FieldEditor';
import { ChatWindow } from './ChatWindow';

export default function App() {
  const [activeView, setActiveView] = useState('review'); // 'review', 'chatbot', 'activity'
  const [selectedProductId, setSelectedProductId] = useState('prod-001');
  const [productData, setProductData] = useState(null);
  const [selectedField, setSelectedField] = useState(null);
  const [editingField, setEditingField] = useState(null);

  const API_BASE = 'http://localhost:8000';

  useEffect(() => {
    if (selectedProductId) {
      fetchProduct(selectedProductId);
    }
  }, [selectedProductId]);

  const fetchProduct = async (id) => {
    try {
      const res = await fetch(`${API_BASE}/api/review/product/${id}`);
      const json = await res.json();
      setProductData(json.product);
      if (json.product?.fields?.length > 0) {
        setSelectedField(json.product.fields[0]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleAccept = async (fieldId) => {
    try {
      await fetch(`${API_BASE}/api/review/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ field_id: fieldId })
      });
      fetchProduct(selectedProductId);
    } catch (err) {
      console.error(err);
    }
  };

  const handleReject = async (fieldId) => {
    try {
      await fetch(`${API_BASE}/api/review/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ field_id: fieldId })
      });
      fetchProduct(selectedProductId);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSaveCorrection = async (fieldId, correctedValue, reason) => {
    try {
      await fetch(`${API_BASE}/api/review/correct`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          field_id: fieldId,
          corrected_value: correctedValue,
          reason
        })
      });
      fetchProduct(selectedProductId);
    } catch (err) {
      console.error(err);
    }
  };

  const handleBatchAccept = async () => {
    try {
      await fetch(`${API_BASE}/api/review/batch-approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: selectedProductId })
      });
      fetchProduct(selectedProductId);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div id="app">
      {/* Sidebar */}
      <nav className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-icon">⚡</div>
          <span className="brand-name">CatalogIQ</span>
        </div>

        <div className="sidebar-nav">
          <button
            className={`nav-item ${activeView === 'review' ? 'active' : ''}`}
            onClick={() => setActiveView('review')}
          >
            📋 <span>Review Queue</span>
          </button>
          <button
            className={`nav-item ${activeView === 'chatbot' ? 'active' : ''}`}
            onClick={() => setActiveView('chatbot')}
          >
            💬 <span>AI Assistant</span>
          </button>
        </div>

        <div className="sidebar-footer">
          <div className="user-info">
            <div className="user-avatar">M4</div>
            <div className="user-details">
              <span className="user-name">Member 4</span>
              <span className="user-role">Review Lead</span>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="main-content">
        {activeView === 'review' && (
          <div className="review-layout">
            <ReviewQueue
              selectedProductId={selectedProductId}
              onSelectProduct={(id) => setSelectedProductId(id)}
              apiBaseUrl={API_BASE}
            />

            <main className="review-panel">
              <div className="review-panel-header">
                <div className="review-breadcrumb">
                  {productData ? (
                    <span><strong>{productData.name}</strong> ({productData.sku})</span>
                  ) : (
                    <span>Select a product</span>
                  )}
                </div>
                <div className="review-actions">
                  <button className="btn btn-ghost btn-sm" onClick={handleBatchAccept}>
                    ✓ Batch Accept ≥75%
                  </button>
                </div>
              </div>

              <div className="field-cards-container">
                {productData?.fields?.map((f) => (
                  <ReviewCard
                    key={f.id}
                    field={f}
                    isSelected={selectedField?.id === f.id}
                    onSelectField={(field) => setSelectedField(field)}
                    onAccept={handleAccept}
                    onEdit={(field) => setEditingField(field)}
                    onReject={handleReject}
                    onAutoResolve={handleAccept}
                  />
                ))}
              </div>
            </main>

            {/* Evidence Panel */}
            <aside className="evidence-panel">
              <div className="panel-header">
                <h3>Source Evidence</h3>
              </div>
              <div className="evidence-content" style={{ padding: '16px' }}>
                {selectedField ? (
                  <div className="evidence-block">
                    <div className="evidence-field-name">Evidence for: {selectedField.name}</div>
                    {selectedField.sources?.map((s, idx) => (
                      <div key={idx} className="evidence-source" style={{ marginBottom: '12px' }}>
                        <div className="evidence-source-header">
                          <span>📄 {s.doc} ({s.loc})</span>
                        </div>
                        <div className="evidence-snippet" dangerouslySetInnerHTML={{ __html: s.snippet }} />
                      </div>
                    ))}
                    <div className="ev-reasoning" style={{ marginTop: '12px' }}>
                      <h4>AI Reasoning</h4>
                      <p>{selectedField.reasoning}</p>
                    </div>
                  </div>
                ) : (
                  <div className="evidence-empty">Click a field card to view source document grounding.</div>
                )}
              </div>
            </aside>
          </div>
        )}

        {activeView === 'chatbot' && (
          <ChatWindow
            activeProduct={productData}
            activeField={selectedField}
            onNavigateToField={(prodId, fieldId) => {
              setSelectedProductId(prodId);
              setActiveView('review');
            }}
            apiBaseUrl={API_BASE}
          />
        )}
      </div>

      <FieldEditor
        field={editingField}
        isOpen={!!editingField}
        onClose={() => setEditingField(null)}
        onSave={handleSaveCorrection}
      />
    </div>
  );
}
