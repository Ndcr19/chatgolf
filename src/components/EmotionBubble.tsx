import { useState } from 'react';
import './EmotionBubble.css';

interface EmotionBubbleProps {
  enabled: boolean;
  disabled?: boolean;
  onToggle: (enabled: boolean) => Promise<void> | void;
}

const EmotionBubble = ({ enabled, disabled = false, onToggle }: EmotionBubbleProps) => {
  const [busy, setBusy] = useState(false);

  const handleClick = async () => {
    if (disabled || busy) return;
    try {
      setBusy(true);
      await onToggle(!enabled);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="emotion-bubble" aria-live="polite">
      <button
        className={`emotion-toggle ${enabled ? 'on' : 'off'}`}
        onClick={handleClick}
        disabled={disabled || busy}
        aria-pressed={enabled}
        aria-label="Activar/Desactivar capa emocional"
        title="Capa emocional (modelos)"
      >
        <span className="dot" />
        <span className="label">Emoción: {enabled ? 'ON' : 'OFF'}</span>
      </button>
    </div>
  );
};

export default EmotionBubble;
