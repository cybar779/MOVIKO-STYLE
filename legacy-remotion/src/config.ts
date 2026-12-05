export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;
export const TOTAL_FRAMES = 2355;
export const VO_END_FRAME = 2279;

export const PALETTE = {
  wallCream: '#F2E6C6',
  wallGreen: '#2E7D5B',
  floorCream: '#E8DCC0',
  floorGrout: '#D6C9A8',
  doorWood: '#8A5A32',
  doorFrame: '#F5F1E6',
  signBlue: '#1E4A8A',
  posterRed: '#E53935',
  shirtWhite: '#F8F8F2',
  pantsGray: '#8A8F96',
  shoeBlack: '#171717',
  skin: '#D99A5B',
  hairBlack: '#141414',
  blushPink: '#F2A0A0',
  sweatBlue: '#7DCDFA',
  teacherHijab: '#9C4A2F',
  teacherBlazer: '#30485C',
  friendHair: '#34241A',
  girlHijab: '#F5F5F0',
  deskWood: '#B6804C',
  deskLeg: '#464B52',
  boardGreen: '#26563C',
  boardFrame: '#96663A',
  skyBlue: '#A8D8EA',
  nightWall: '#A0AABE',
  bedSheet: '#5A82AF',
  pillow: '#F0F0EB',
  subWhite: '#FFFFFF',
  titleYellow: '#FFD93D',
  speakerBg: '#111111',
} as const;

export interface SubtitleCue {
  start: number;
  end: number;
  text: string;
  speaker: string | null;
}

export const SUBTITLES: SubtitleCue[] = [
  { start: 2,    end: 96,   text: 'PERNAH NGGAK SIH LU NGALAMIN\nKEJADIAN PALING MENEGANGKAN DI SEKOLAH?', speaker: null },
  { start: 106,  end: 162,  text: 'BUKAN KARENA DIPANGGIL GURU BK,', speaker: null },
  { start: 169,  end: 259,  text: 'TAPI KARENA KETAHUAN\nNYONTEK SAAT UJIAN!', speaker: null },
  { start: 270,  end: 350,  text: 'PAGI ITU, SUASANA KELAS\nMENDADAK TEGANG.', speaker: null },
  { start: 355,  end: 377,  text: 'KENAPA?', speaker: null },
  { start: 381,  end: 442,  text: 'KARENA HARI INI ADALAH\nHARI UJIAN.', speaker: null },
  { start: 448,  end: 508,  text: 'SEMUA SISWA TERLIHAT\nSIBUK BELAJAR,', speaker: null },
  { start: 513,  end: 566,  text: 'SEMENTARA GUE CUMA BISA\nDUDUK SANTAI', speaker: null },
  { start: 566,  end: 660,  text: 'KARENA SEMALAM LEBIH MEMILIH\nTIDUR DARIPADA BELAJAR.', speaker: null },
  { start: 667,  end: 755,  text: 'SAMPAI AKHIRNYA GURU MASUK\nDAN MEMBAGIKAN SOAL UJIAN.', speaker: null },
  { start: 761,  end: 839,  text: 'BEGITU MELIHAT SOAL NOMOR SATU,\nGUE LANGSUNG PANIK.', speaker: null },
  { start: 846,  end: 920,  text: 'DIBACA BERKALI-KALI,\nTETAP AJA NGGAK NGERTI.', speaker: null },
  { start: 928,  end: 985,  text: 'RASANYA KAYAK LAGI BACA\nBAHASA ALIEN!', speaker: null },
  { start: 992,  end: 1090, text: 'AKHIRNYA, GUE PUNYA IDE BUAT\nMELIRIK JAWABAN TEMAN SEBELAH.', speaker: null },
  { start: 1097, end: 1128, text: 'AWALNYA AMAN,', speaker: null },
  { start: 1132, end: 1205, text: 'SATU SOAL BERHASIL,\nDUA SOAL BERHASIL.', speaker: null },
  { start: 1211, end: 1291, text: 'GUE MULAI MERASA JADI SISWA\nPALING JENIUS HARI ITU.', speaker: null },
  { start: 1300, end: 1326, text: 'TAPI TIBA-TIBA...', speaker: null },
  { start: 1332, end: 1376, text: '"HEI! KAMU LAGI NGAPAIN?!"', speaker: 'BU GURU' },
  { start: 1384, end: 1414, text: 'GUE LANGSUNG KAGET!', speaker: null },
  { start: 1418, end: 1489, text: 'TERNYATA GURU UDAH BERDIRI\nTEPAT DI BELAKANG GUE.', speaker: null },
  { start: 1497, end: 1554, text: 'DENGAN WAJAH POLOS,\nGUE LANGSUNG MENJAWAB,', speaker: null },
  { start: 1561, end: 1645, text: '"NGGAK NGAPA-NGAPAIN, BU.\nSAYA CUMA LAGI LIHAT INSPIRASI."', speaker: 'GUE' },
  { start: 1651, end: 1677, text: 'GURU PUN MENJAWAB,', speaker: null },
  { start: 1683, end: 1732, text: '"INSPIRASI KOK LIHAT\nJAWABAN TEMAN?"', speaker: 'BU GURU' },
  { start: 1739, end: 1806, text: 'SEKETIKA SATU KELAS\nLANGSUNG KETAWA.', speaker: null },
  { start: 1812, end: 1897, text: 'BELUM SELESAI DIPERMALUKAN,\nTEMAN SEBELAH GUE MALAH NYELETUK,', speaker: null },
  { start: 1904, end: 2027, text: '"BU, KAYAKNYA DIA BUKAN CUMA\nBUTUH CONTEKAN, TAPI BUTUH LES PRIVAT JUGA!"', speaker: 'TEMAN SEBELAH' },
  { start: 2033, end: 2114, text: 'GUE CUMA BISA DIAM SAMBIL\nMENATAP KERTAS UJIAN.', speaker: null },
  { start: 2120, end: 2204, text: 'DAN PARAHNYA, SETELAH SEMUA\nKEJADIAN ITU...', speaker: null },
  { start: 2210, end: 2273, text: 'GUE MASIH BELUM BISA\nJAWAB NOMOR SATU!', speaker: null },
];

export type ShotLocation = 'corridor' | 'classroom' | 'bedroom' | 'desk' | 'outro';
export type ShotSize = 'wide' | 'medium' | 'cu' | 'ecu' | 'twoshot' | 'outro';

export interface ShotSpec {
  id: string;
  start: number;
  end: number;
  loc: ShotLocation;
  size: ShotSize;
  camPos: [number, number, number];
  camTarget: [number, number, number];
  fov: number;
}

export const SHOTS: ShotSpec[] = [
  { id: '1a',    start: 0,    end: 106,  loc: 'corridor',  size: 'wide',    camPos: [0, 1.65, 4.0],     camTarget: [0, 1.35, -1.2],    fov: 48 },
  { id: '1b',    start: 106,  end: 169,  loc: 'corridor',  size: 'medium',  camPos: [-0.55, 1.35, 2.2], camTarget: [-1.1, 1.15, -0.6], fov: 42 },
  { id: '1c',    start: 169,  end: 269,  loc: 'corridor',  size: 'ecu',     camPos: [0.08, 1.55, 1.25], camTarget: [0.08, 1.58, -1.4], fov: 42 },
  { id: '2a',    start: 269,  end: 448,  loc: 'classroom', size: 'wide',    camPos: [-2.1, 2.25, 2.55], camTarget: [0.15, 1.05, -0.2], fov: 52 },
  { id: '2b',    start: 448,  end: 513,  loc: 'classroom', size: 'medium',  camPos: [-0.95, 1.4, -0.4], camTarget: [-0.3, 0.95, 1.35], fov: 40 },
  { id: '2c',    start: 513,  end: 566,  loc: 'classroom', size: 'cu',      camPos: [0.45, 1.32, 0.7],  camTarget: [0, 1.08, -0.7],    fov: 38 },
  { id: '2d',    start: 566,  end: 667,  loc: 'bedroom',   size: 'wide',    camPos: [1.1, 1.75, 1.85],  camTarget: [-0.25, 0.85, -1],  fov: 46 },
  { id: '3a',    start: 667,  end: 761,  loc: 'classroom', size: 'wide',    camPos: [1.6, 1.95, -2.2],  camTarget: [-0.3, 1.15, 0.6],  fov: 50 },
  { id: '4a',    start: 761,  end: 846,  loc: 'desk',      size: 'cu',      camPos: [0.15, 1.32, 0.52], camTarget: [0, 1.12, -0.72],   fov: 36 },
  { id: '4b',    start: 846,  end: 992,  loc: 'desk',      size: 'ecu',     camPos: [0, 1.48, -0.15],   camTarget: [0, 0.75, -0.28],   fov: 32 },
  { id: '5a',    start: 992,  end: 1097, loc: 'desk',      size: 'twoshot', camPos: [0.65, 1.42, 1.25], camTarget: [0.65, 1.0, -0.6],  fov: 44 },
  { id: '5b',    start: 1097, end: 1211, loc: 'desk',      size: 'ecu',     camPos: [1.35, 1.46, -0.14],camTarget: [1.35, 0.75, -0.28],fov: 32 },
  { id: '5c',    start: 1211, end: 1300, loc: 'desk',      size: 'cu',      camPos: [0.15, 1.28, 0.45], camTarget: [0, 1.12, -0.75],   fov: 34 },
  { id: '6a',    start: 1300, end: 1332, loc: 'desk',      size: 'medium',  camPos: [0.65, 1.45, 0.65], camTarget: [-0.05, 1.22, -1.35], fov: 44 },
  { id: '6b',    start: 1332, end: 1384, loc: 'desk',      size: 'cu',      camPos: [-0.1, 1.4, 0.15],  camTarget: [-0.15, 1.18, -1.55], fov: 36 },
  { id: '6c',    start: 1384, end: 1497, loc: 'desk',      size: 'twoshot', camPos: [1.85, 1.65, 0.85], camTarget: [-0.1, 1.15, -1.05], fov: 46 },
  { id: '7a',    start: 1497, end: 1651, loc: 'desk',      size: 'cu',      camPos: [0.55, 1.32, 0.25], camTarget: [0, 1.15, -0.75],   fov: 36 },
  { id: '7b',    start: 1651, end: 1739, loc: 'desk',      size: 'medium',  camPos: [0.45, 1.42, -0.1], camTarget: [-0.15, 1.24, -1.55], fov: 38 },
  { id: '7c',    start: 1739, end: 1812, loc: 'classroom', size: 'wide',    camPos: [-2.35, 2.1, 2.45], camTarget: [0.15, 1.0, -0.25], fov: 52 },
  { id: '7d',    start: 1812, end: 2033, loc: 'desk',      size: 'twoshot', camPos: [0.4, 1.38, 0.65],  camTarget: [1.15, 1.1, -0.75], fov: 40 },
  { id: '8a',    start: 2033, end: 2210, loc: 'desk',      size: 'medium',  camPos: [0.4, 1.34, 0.5],   camTarget: [0, 1.05, -0.65],   fov: 38 },
  { id: '8b',    start: 2210, end: 2279, loc: 'desk',      size: 'ecu',     camPos: [0.08, 1.28, 0.38], camTarget: [0, 1.12, -0.75],   fov: 34 },
  { id: 'outro', start: 2279, end: 2355, loc: 'outro',     size: 'outro',   camPos: [0.08, 1.28, 0.38], camTarget: [0, 1.12, -0.75],   fov: 34 },
];
