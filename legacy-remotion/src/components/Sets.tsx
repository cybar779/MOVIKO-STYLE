import React from 'react';
import { PALETTE } from '../config';

export const DeskAndChair: React.FC<{ position: [number, number, number] }> = ({ position }) => {
  const [x, y, z] = position;
  return (
    <group position={[x, y, z]}>
      <mesh position={[0, 0.72, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.92, 0.06, 0.62]} />
        <meshStandardMaterial color={PALETTE.deskWood} roughness={0.85} />
      </mesh>
      <mesh position={[0, 0.755, 0.02]}>
        <boxGeometry args={[0.3, 0.01, 0.4]} />
        <meshStandardMaterial color="#FCFAF4" />
      </mesh>
      <mesh position={[0, 0.42, -0.5]}>
        <boxGeometry args={[0.48, 0.06, 0.46]} />
        <meshStandardMaterial color={PALETTE.deskWood} />
      </mesh>
      <mesh position={[0, 0.7, -0.71]}>
        <boxGeometry args={[0.48, 0.5, 0.06]} />
        <meshStandardMaterial color={PALETTE.deskWood} />
      </mesh>
    </group>
  );
};

export const SetCorridor: React.FC = () => (
  <group>
    <mesh position={[0, -0.05, 1.5]} receiveShadow>
      <boxGeometry args={[10, 0.1, 8]} />
      <meshStandardMaterial color={PALETTE.floorCream} roughness={0.5} />
    </mesh>
    <mesh position={[0, 0.7, -1.6]}><boxGeometry args={[10, 1.4, 0.2]} /><meshStandardMaterial color={PALETTE.wallGreen} /></mesh>
    <mesh position={[0, 2.5, -1.6]}><boxGeometry args={[10, 2.2, 0.2]} /><meshStandardMaterial color={PALETTE.wallCream} /></mesh>
    {[-1.45, 1.45].map((dx, i) => (
      <group key={i}>
        <mesh position={[dx, 1.15, -1.48]}><boxGeometry args={[1.3, 2.3, 0.08]} /><meshStandardMaterial color={PALETTE.doorFrame} /></mesh>
        <mesh position={[dx, 1.12, -1.44]}><boxGeometry args={[1.14, 2.18, 0.06]} /><meshStandardMaterial color={PALETTE.doorWood} /></mesh>
      </group>
    ))}
  </group>
);

export const SetClassroom: React.FC = () => (
  <group>
    <mesh position={[0, -0.05, 0]} receiveShadow>
      <boxGeometry args={[10, 0.1, 10]} />
      <meshStandardMaterial color={PALETTE.floorCream} roughness={0.5} />
    </mesh>
    <mesh position={[0, 0.7, 3.2]}><boxGeometry args={[9, 1.4, 0.2]} /><meshStandardMaterial color={PALETTE.wallGreen} /></mesh>
    <mesh position={[0, 2.5, 3.2]}><boxGeometry args={[9, 2.2, 0.2]} /><meshStandardMaterial color={PALETTE.wallCream} /></mesh>
    <mesh position={[-3.8, 0.7, 0]}><boxGeometry args={[0.2, 1.4, 9]} /><meshStandardMaterial color={PALETTE.wallGreen} /></mesh>
    <mesh position={[-3.8, 2.5, 0]}><boxGeometry args={[0.2, 2.2, 9]} /><meshStandardMaterial color={PALETTE.wallCream} /></mesh>
    <mesh position={[0, 1.85, 3.06]}>
      <boxGeometry args={[2.8, 1.4, 0.06]} />
      <meshStandardMaterial color={PALETTE.boardGreen} />
    </mesh>
  </group>
);

export const SetBedroom: React.FC = () => (
  <group>
    <mesh position={[0, -0.05, 0]}><boxGeometry args={[7, 0.1, 7]} /><meshStandardMaterial color="#918C82" /></mesh>
    <mesh position={[0, 1.8, -2.2]}><boxGeometry args={[7, 3.6, 0.2]} /><meshStandardMaterial color={PALETTE.nightWall} /></mesh>
    <mesh position={[-0.3, 0.25, -0.8]}><boxGeometry args={[1.5, 0.45, 2.2]} /><meshStandardMaterial color={PALETTE.doorWood} /></mesh>
    <mesh position={[-0.3, 0.52, -0.8]}><boxGeometry args={[1.42, 0.22, 2.1]} /><meshStandardMaterial color={PALETTE.bedSheet} /></mesh>
    <mesh position={[-0.3, 0.68, -1.55]}><boxGeometry args={[0.85, 0.18, 0.46]} /><meshStandardMaterial color={PALETTE.pillow} /></mesh>
  </group>
);
