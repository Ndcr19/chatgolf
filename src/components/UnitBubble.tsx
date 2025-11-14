import { useState } from 'react';
import './UnitBubble.css';

export type Unit = 'yardas' | 'metros' | 'pies' | null;

interface UnitBubbleProps {
  unit: Unit;
  onChangeUnit: (unit: Exclude<Unit, null>) => Promise<void> | void;
  disabled?: boolean;
}

const human = (u: Unit) => (u ? u : '—');

const UnitBubble = ({ unit, onChangeUnit, disabled = false }: UnitBubbleProps) => {
  const [open, setOpen] = useState(false);

  const handlePick = async (u: Exclude<Unit, null>) => {
    setOpen(false);
    await onChangeUnit(u);
  };

  return (
    <div className="unit-bubble" aria-live="polite">
      <button
        className="unit-toggle"
        onClick={() => setOpen((v) => !v)}
        disabled={disabled}
        aria-expanded={open}
        aria-label="Cambiar unidad"
        title="Cambiar unidad"
      >
        <span className="dot" />
        <span className="label">{human(unit)}</span>
      </button>

      {open && (
        <div className="unit-menu" role="menu">
          <button role="menuitem" onClick={() => handlePick('yardas')} disabled={disabled}>
            Yardas
          </button>
          <button role="menuitem" onClick={() => handlePick('metros')} disabled={disabled}>
            Metros
          </button>
          <button role="menuitem" onClick={() => handlePick('pies')} disabled={disabled}>
            Pies
          </button>
        </div>
      )}
    </div>
  );
};

export default UnitBubble;
