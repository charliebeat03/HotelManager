export type Hotel = { id: string; name: string; city: string; rooms: number; occupancy: number; status: 'Operativo' | 'En revisión' };
export type Reservation = { id: string; guest: string; hotel: string; room: string; checkIn: string; checkOut: string; status: 'Confirmada' | 'Pendiente' | 'En curso' | 'Finalizada' | 'Cancelada'; amount: number };
const initialHotels: Hotel[] = [
 { id:'HT-001', name:'Grand Bahía', city:'La Habana', rooms:124, occupancy:82, status:'Operativo' },
 { id:'HT-002', name:'Costa Azul Resort', city:'Varadero', rooms:96, occupancy:74, status:'Operativo' },
 { id:'HT-003', name:'Sierra Verde', city:'Santiago de Cuba', rooms:68, occupancy:61, status:'En revisión' }
];
const initialReservations: Reservation[] = [
 {id:'RS-2048',guest:'Elena Rodríguez',hotel:'Grand Bahía',room:'304',checkIn:'2026-12-17',checkOut:'2026-12-21',status:'Confirmada',amount:640},
 {id:'RS-2049',guest:'Daniel Pérez',hotel:'Costa Azul Resort',room:'112',checkIn:'2026-12-17',checkOut:'2026-12-19',status:'Pendiente',amount:320},
 {id:'RS-2050',guest:'María González',hotel:'Sierra Verde',room:'205',checkIn:'2026-12-18',checkOut:'2026-12-22',status:'En curso',amount:480},
 {id:'RS-2051',guest:'Carlos Vega',hotel:'Grand Bahía',room:'410',checkIn:'2026-12-19',checkOut:'2026-12-23',status:'Confirmada',amount:720}
];
function read<T>(key:string, fallback:T):T { try { const raw=localStorage.getItem(key); return raw ? JSON.parse(raw) as T : fallback; } catch { return fallback; } }
export const getHotels=()=>read<Hotel[]>('hm.hotels',initialHotels);
export const saveHotels=(items:Hotel[])=>localStorage.setItem('hm.hotels',JSON.stringify(items));
export const getReservations=()=>read<Reservation[]>('hm.reservations',initialReservations);
export const saveReservations=(items:Reservation[])=>localStorage.setItem('hm.reservations',JSON.stringify(items));