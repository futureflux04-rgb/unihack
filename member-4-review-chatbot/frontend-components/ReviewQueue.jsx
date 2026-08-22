import React, { useState, useEffect } from 'react';

const CATEGORY_COLORS = {
  Electrical: 'hsl(220, 82%, 60%)',
  Mechanical: 'hsl(25,  85%, 58%)',
  Lighting:   'hsl(48,  95%, 55%)',
  Thermal:    'hsl(5,   78%, 60%)',
  Robotics:   'hsl(275, 85%, 65%)',
  Sensory:    'hsl(180, 85%, 50%)',
  Hydraulics: 'hsl(195, 90%, 55%)',
  Safety:     'hsl(350, 85%, 60%)',
  Energy:     'hsl(145, 80%, 50%)',
  Filtration: 'hsl(315, 75%, 60%)'
};

const CATEGORY_EMOJIS = {
  Electrical: '⚡', Mechanical: '🔧', Lighting: '💡', Thermal: '🌡️',
  Robotics: '🤖', Sensory: '📡', Hydraulics: '⚙️', Safety: '🛡️',
  Energy: '🔋', Filtration: '🧪'
};

export const ReviewQueue = ({ selectedProductId, onSelectProduct, apiBaseUrl = 'http://localhost:8000' }) => {
  const [products, setProducts] = useState([]);
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchQueue();
  }, [filter, search]);

  const fetchQueue = async () => {
    try {
      setLoading(true);
      const res = await fetch(`${apiBaseUrl}/api/review/queue?filter_type=${filter}&search=${encodeURIComponent(search)}`);
      const data = await res.json();
      setProducts(data.items || []);
    } catch (err) {
      console.error('Failed to load review queue', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <aside className="queue-panel" aria-label="Review queue">
      <div className="panel-header">
        <h2>Review Queue</h2>
        <span className="queue-stat">{products.length} products</span>
      </div>

      <div className="queue-filter-container">
        <div className="queue-search-box">
          <input
            type="text"
            className="queue-search-input"
            placeholder="Search catalog..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <div className="filter-chips-row">
          {['all', 'critical', 'conflicts', 'done'].map((f) => (
            <button
              key={f}
              className={`filter-chip ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f === 'all' && 'All'}
              {f === 'critical' && '🔥 <50%'}
              {f === 'conflicts' && '⚠️ Conflicts'}
              {f === 'done' && '✓ Done'}
            </button>
          ))}
        </div>
      </div>

      <div className="queue-list">
        {loading ? (
          <div className="loading-state">Loading queue...</div>
        ) : (
          products.map((p) => {
            const catColor = CATEGORY_COLORS[p.category] || 'var(--clr-primary)';
            const emoji = CATEGORY_EMOJIS[p.category] || '📦';
            const isSelected = p.id === selectedProductId;
            const ringPct = p.totalFields > 0 ? Math.round(((p.totalFields - p.pendingCount) / p.totalFields) * 100) : 0;

            return (
              <div
                key={p.id}
                className={`queue-item ${p.isDone ? 'completed' : ''} ${isSelected ? 'selected' : ''}`}
                style={{ '--cat': catColor }}
                onClick={() => onSelectProduct(p.id)}
              >
                <div className="qi-header-row">
                  <div className="qi-progress-ring">
                    <span className="qi-ring-emoji">{emoji}</span>
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div className="qi-name truncate">{p.name}</div>
                    <div className="qi-sku">{p.sku}</div>
                  </div>
                  <span className={`qi-badge ${p.isDone ? 'done' : 'pending'}`}>
                    {p.isDone ? '✓' : `${p.pendingCount} left`}
                  </span>
                </div>
                <div className="qi-conf-bar">
                  <div
                    className="qi-conf-bar-fill"
                    style={{ width: `${Math.round(p.avgConfidence * 100)}%`, background: catColor }}
                  />
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
};
