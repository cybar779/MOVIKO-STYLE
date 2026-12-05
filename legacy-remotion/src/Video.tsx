import React from 'react';
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { WIDTH, HEIGHT, SHOTS } from './config';
import { Character } from './components/Character';
import { DeskAndChair, SetBedroom, SetClassroom, SetCorridor } from './components/Sets';
import { Overlays } from './components/Overlays';

export const MainVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const shot = SHOTS.find((s) => frame >= s.start && frame < s.end) ?? SHOTS[SHOTS.length - 1];
  const bob = Math.sin(frame * 0.14) * 0.015;
  const isFlashback = shot.id === '2d';

  return (
    <AbsoluteFill style={{ backgroundColor: '#A8D8EA', filter: isFlashback ? 'grayscale(1) contrast(0.9)' : 'none' }}>
      <Audio src={staticFile('audio/vo.mp3')} volume={1} />
      <ThreeCanvas
        width={WIDTH}
        height={HEIGHT}
        camera={{ position: shot.camPos, fov: shot.fov }}
      >
        <ambientLight intensity={0.65} />
        <directionalLight position={[-4, 8, 5]} intensity={1.1} castShadow />

        {shot.loc === 'corridor' && (
          <>
            <SetCorridor />
            <Character position={[0, 0, 0]} role="raka" bob={bob} />
          </>
        )}

        {(shot.loc === 'classroom' || shot.loc === 'desk' || shot.loc === 'outro') && (
          <>
            <SetClassroom />
            <DeskAndChair position={[0, 0, -0.3]} />
            <DeskAndChair position={[1.35, 0, -0.3]} />
            <Character position={[0, 0, -0.75]} role="raka" pose="sit_write" bob={bob} />
            <Character position={[1.35, 0, -0.75]} role="teman" pose="sit_write" bob={bob} />
            {['6a', '6b', '6c', '7a', '7b', '7d'].includes(shot.id) && (
              <Character position={[-0.25, 0, -1.55]} role="guru" pose="hips" bob={bob} />
            )}
          </>
        )}

        {shot.loc === 'bedroom' && <SetBedroom />}
      </ThreeCanvas>
      <Overlays frame={frame} isOutro={shot.id === 'outro'} />
    </AbsoluteFill>
  );
};
