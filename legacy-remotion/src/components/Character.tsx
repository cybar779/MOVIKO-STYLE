import React from 'react';
import { PALETTE } from '../config';

export type CharacterRole = 'raka' | 'guru' | 'teman' | 'siswa';
export type CharacterPose = 'stand' | 'sit' | 'sit_relax' | 'sit_write' | 'hips' | 'point';

interface CharacterProps {
  position: [number, number, number];
  rotationY?: number;
  role?: CharacterRole;
  pose?: CharacterPose;
  bob?: number;
  headTurn?: number;
}

export const Character: React.FC<CharacterProps> = ({
  position,
  rotationY = 0,
  role = 'raka',
  pose = 'stand',
  bob = 0,
  headTurn = 0,
}) => {
  const isSeated = pose.startsWith('sit');
  const shirt = role === 'guru' ? PALETTE.teacherBlazer : PALETTE.shirtWhite;
  const pants = role === 'guru' ? '#262A30' : PALETTE.pantsGray;
  const hair =
    role === 'raka'
      ? PALETTE.hairBlack
      : role === 'guru'
      ? PALETTE.teacherHijab
      : role === 'teman'
      ? PALETTE.friendHair
      : PALETTE.girlHijab;
  const hasHijab = role === 'guru' || role === 'siswa';
  const torsoY = isSeated ? 0.68 : 0.72;
  const headY = torsoY + 0.5;

  return (
    <group position={[position[0], position[1] + bob, position[2]]} rotation={[0, rotationY, 0]}>
      {/* Legs & Shoes */}
      {!isSeated ? (
        <>
          <mesh position={[-0.1, 0.25, 0]} castShadow>
            <boxGeometry args={[0.16, 0.42, 0.18]} />
            <meshStandardMaterial color={pants} roughness={0.85} />
          </mesh>
          <mesh position={[0.1, 0.25, 0]} castShadow>
            <boxGeometry args={[0.16, 0.42, 0.18]} />
            <meshStandardMaterial color={pants} roughness={0.85} />
          </mesh>
          <mesh position={[-0.1, 0.06, 0.04]} castShadow>
            <boxGeometry args={[0.18, 0.12, 0.26]} />
            <meshStandardMaterial color={PALETTE.shoeBlack} roughness={0.7} />
          </mesh>
          <mesh position={[0.1, 0.06, 0.04]} castShadow>
            <boxGeometry args={[0.18, 0.12, 0.26]} />
            <meshStandardMaterial color={PALETTE.shoeBlack} roughness={0.7} />
          </mesh>
        </>
      ) : (
        <>
          <mesh position={[-0.1, 0.42, 0.14]}><boxGeometry args={[0.16, 0.16, 0.34]} /><meshStandardMaterial color={pants} /></mesh>
          <mesh position={[0.1, 0.42, 0.14]}><boxGeometry args={[0.16, 0.16, 0.34]} /><meshStandardMaterial color={pants} /></mesh>
          <mesh position={[-0.1, 0.22, 0.26]}><boxGeometry args={[0.15, 0.3, 0.15]} /><meshStandardMaterial color={pants} /></mesh>
          <mesh position={[0.1, 0.22, 0.26]}><boxGeometry args={[0.15, 0.3, 0.15]} /><meshStandardMaterial color={pants} /></mesh>
        </>
      )}

      {/* Torso */}
      <mesh position={[0, torsoY, 0]} castShadow>
        <boxGeometry args={[0.44, 0.48, 0.26]} />
        <meshStandardMaterial color={shirt} roughness={0.85} />
      </mesh>

      {/* Arms */}
      <mesh position={[-0.28, torsoY + 0.02, pose === 'sit_write' ? 0.14 : 0]} castShadow>
        <boxGeometry args={[0.13, 0.34, 0.13]} />
        <meshStandardMaterial color={PALETTE.skin} roughness={0.8} />
      </mesh>
      <mesh position={[0.28, torsoY + 0.02, pose === 'sit_write' ? 0.14 : 0]} castShadow>
        <boxGeometry args={[0.13, 0.34, 0.13]} />
        <meshStandardMaterial color={PALETTE.skin} roughness={0.8} />
      </mesh>

      {/* Big Blocky Head (width 0.64 ~ 1.45x torso) */}
      <group position={[0, headY, 0]} rotation={[0, headTurn, 0]}>
        <mesh castShadow>
          <boxGeometry args={[0.64, 0.54, 0.5]} />
          <meshStandardMaterial color={PALETTE.skin} roughness={0.8} />
        </mesh>

        {/* Eyes */}
        <mesh position={[-0.14, 0.02, 0.255]}>
          <boxGeometry args={[0.06, 0.09, 0.02]} />
          <meshBasicMaterial color="#141414" />
        </mesh>
        <mesh position={[0.14, 0.02, 0.255]}>
          <boxGeometry args={[0.06, 0.09, 0.02]} />
          <meshBasicMaterial color="#141414" />
        </mesh>

        {/* Hair / Hijab */}
        {hasHijab ? (
          <>
            <mesh position={[0, 0.18, -0.02]}><boxGeometry args={[0.72, 0.26, 0.58]} /><meshStandardMaterial color={hair} /></mesh>
            <mesh position={[-0.34, -0.04, -0.03]}><boxGeometry args={[0.1, 0.52, 0.54]} /><meshStandardMaterial color={hair} /></mesh>
            <mesh position={[0.34, -0.04, -0.03]}><boxGeometry args={[0.1, 0.52, 0.54]} /><meshStandardMaterial color={hair} /></mesh>
            <mesh position={[0, -0.06, -0.26]}><boxGeometry args={[0.7, 0.52, 0.1]} /><meshStandardMaterial color={hair} /></mesh>
          </>
        ) : (
          <>
            <mesh position={[0, 0.28, -0.02]}><boxGeometry args={[0.7, 0.16, 0.56]} /><meshStandardMaterial color={hair} /></mesh>
            <mesh position={[0, 0.06, -0.24]}><boxGeometry args={[0.66, 0.44, 0.1]} /><meshStandardMaterial color={hair} /></mesh>
            <mesh position={[-0.08, 0.24, 0.25]}><boxGeometry args={[0.36, 0.12, 0.1]} /><meshStandardMaterial color={hair} /></mesh>
          </>
        )}
      </group>
    </group>
  );
};
