import React from 'react';
import { PALETTE, SUBTITLES } from '../config';

export const Overlays: React.FC<{ frame: number; isOutro: boolean }> = ({ frame, isOutro }) => {
  const activeSub = SUBTITLES.find((s) => frame >= s.start && frame < s.end);

  if (isOutro) {
    return (
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: 'rgba(0,0,0,0.55)',
          backdropFilter: 'blur(14px)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: 'Inter, sans-serif',
        }}
      >
        <div
          style={{
            fontSize: 96,
            fontWeight: 900,
            color: PALETTE.titleYellow,
            WebkitTextStroke: '4px #000',
            textShadow: '4px 6px 0 #000',
          }}
        >
          BERSAMBUNG...
        </div>
        <div
          style={{
            fontSize: 46,
            fontWeight: 800,
            color: '#FFFFFF',
            marginTop: 18,
            WebkitTextStroke: '2px #000',
          }}
        >
          Bagian 2: Les Privat Dadakan
        </div>
        <div style={{ position: 'absolute', bottom: 140, fontSize: 38, fontWeight: 900 }}>
          <span style={{ color: '#FFFFFF' }}>KACA</span>
          <span style={{ color: PALETTE.titleYellow }}>URUS</span>
        </div>
      </div>
    );
  }

  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', fontFamily: 'Inter, sans-serif' }}>
      {/* Branding */}
      <div style={{ position: 'absolute', top: 44, left: 44 }}>
        <div style={{ fontSize: 30, fontWeight: 900, textShadow: '2px 2px 0 #000' }}>
          <span style={{ color: '#FFFFFF' }}>KACA</span>
          <span style={{ color: PALETTE.titleYellow }}>URUS</span>
        </div>
        <div style={{ fontSize: 22, fontWeight: 600, color: 'rgba(255,255,255,0.65)' }}>@kacaurus</div>
      </div>

      {/* Title Hook */}
      {frame < 106 && (
        <div
          style={{
            position: 'absolute',
            top: 190,
            width: '100%',
            textAlign: 'center',
            fontSize: 92,
            fontWeight: 900,
            lineHeight: 1.05,
            WebkitTextStroke: '4px #000',
            textShadow: '4px 6px 0 #000',
          }}
        >
          <div style={{ color: '#FFFFFF' }}>KETAHUAN</div>
          <div style={{ color: PALETTE.titleYellow }}>NYONTEK!</div>
        </div>
      )}

      {/* Subtitle & Speaker Pill */}
      {activeSub && (
        <div
          style={{
            position: 'absolute',
            bottom: 240,
            left: 48,
            right: 48,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
          }}
        >
          {activeSub.speaker && (
            <div
              style={{
                backgroundColor: PALETTE.speakerBg,
                color: '#FFFFFF',
                fontSize: 26,
                fontWeight: 800,
                padding: '8px 18px',
                borderRadius: 10,
                border: '2px solid rgba(255,255,255,0.7)',
                marginBottom: 14,
              }}
            >
              {activeSub.speaker}
            </div>
          )}
          <div
            style={{
              fontSize: 54,
              fontWeight: 800,
              color: '#FFFFFF',
              whiteSpace: 'pre-line',
              lineHeight: 1.15,
              WebkitTextStroke: '3px #000',
              textShadow: '4px 5px 0 #000',
            }}
          >
            {activeSub.text}
          </div>
        </div>
      )}
    </div>
  );
};
