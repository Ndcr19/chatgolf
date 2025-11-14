import './Header.css';

type Unit = 'yardas' | 'metros' | 'pies' | null;

type Mode = 'game' | 'knowledge';

interface HeaderProps {
  unit: Unit;
  mode: Mode;
  onToggleMode: (next: Mode) => void;
}

const Header = ({ unit, mode, onToggleMode }: HeaderProps) => {
  const nextMode: Mode = mode === 'game' ? 'knowledge' : 'game';
  return (
    <header className="header">
      <div className="header-container">
        <div className="header-text">
          <h1 className="header-title">🏌️ Asistente de Golf</h1>
          <p className="header-subtitle">Tu guía personal para elegir el palo perfecto</p>
        </div>
        <div className="unit-indicator" aria-label="Unidad actual" style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <button
            className="unit-badge"
            onClick={() => onToggleMode(nextMode)}
            aria-label="Cambiar modo"
            title="Cambiar modo"
          >
            Modo: {mode === 'game' ? 'Juego' : 'Conocimiento'}
          </button>
          {mode === 'game' && (
            <span className="unit-badge">Unidad: {unit ?? '—'}</span>
          )}
        </div>
      </div>
    </header>
  );
};

export default Header;
