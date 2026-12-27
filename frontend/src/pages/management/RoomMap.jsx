import React, { useState } from 'react';
import { ChevronRight, ChevronDown, Pencil, Plus } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { EmptyState, FormDialog, Modal, money } from '../../components/Elements';
import { roomFields } from './managementConfig';

function BedDiagram({ occupants, capacity }) {
  const count = Math.min(capacity, 6);
  const width = Math.max(110, count * 26 + 38);
  return <svg className="room-plan" viewBox={`0 0 ${width} 54`} role="img" aria-label={`${occupants.length} of ${capacity} beds occupied`}>
    <path className="plan-wall" d={`M${width-24} 48H4V5H${width-4}V48h-8`} />
    <path className="plan-window" d={`M${width/2-12} 5h24`} />
    <path className="plan-door" d={`M${width-24} 48v-16a16 16 0 0 1 16 16`} />
    {Array.from({ length: count }, (_, index) => {
      const filled = occupants.some(person => person.bed === index + 1);
      return <g key={index} transform={`translate(${9 + index * 25},11)`} className={filled ? 'plan-bed-filled' : 'plan-bed-open'}>
        <rect width="19" height="31" rx="2" /><rect className="plan-pillow" x="3" y="3" width="13" height="6" rx="1" />
        <path d="M0 13h19" />
      </g>;
    })}
    {capacity > 6 && <text x={width-27} y="25" className="plan-more">+{capacity-6}</text>}
  </svg>;
}

function RoomTile({ room, onClick }) {
  const occupied = room.occupants.length;
  const names = room.occupants.map(person => person.name);
  return <button className="room-tile" onClick={onClick}>
    <span className="room-tile-top"><strong>Room {room.number}</strong><ChevronRight size={18} aria-hidden="true" /></span>
    <BedDiagram occupants={room.occupants} capacity={room.capacity} />
    <span className="room-tile-bottom"><span>{names.length ? names.join(', ') : 'No residents'}</span>
      <small>{occupied} / {room.capacity} occupied</small></span>
  </button>;
}

function RoomDetails({ room, onClose }) {
  const { data, mutate } = useWorkspace();
  const [dialog, setDialog] = useState('');
  const availableBeds = Array.from({ length: room.capacity }, (_, i) => i + 1).filter(bed => !room.occupants.some(item => item.bed === bed));
  const residents = data.residents.filter(person => !room.occupants.some(item => item.resident === person.id));
  if (dialog === 'assign') return <FormDialog title={`Assign a bed · Room ${room.number}`} onClose={() => setDialog('')} submitLabel="Assign bed"
    fields={[{ name: 'resident', label: 'Resident', type: 'select', options: residents.map(p => ({ value: p.id, label: p.name })) },
      { name: 'bed', label: 'Bed', type: 'select', options: availableBeds.map(b => ({ value: b, label: `Bed ${b}` })) }]}
    onSubmit={values => mutate('allocations/', 'POST', { ...values, room: room.id }, 'Bed assigned.')} />;
  if (dialog === 'edit') return <FormDialog title={`Edit room ${room.number}`} fields={roomFields} initial={room} onClose={() => setDialog('')}
    onSubmit={values => mutate(`rooms/${room.id}/`, 'PATCH', Object.fromEntries(roomFields.map(f => [f.name, values[f.name]])), 'Room updated.')} />;
  return <Modal title={`Room ${room.number}`} onClose={onClose}>
    <p className="modal-description">Floor {room.floor} · {room.occupants.length} of {room.capacity} beds occupied · {money(room.monthly_rent)} / month</p>
    <div className="detail-list">{room.occupants.map(person => <div className="detail-row" key={person.id}>
      <span><strong>{person.name}</strong><small>Bed {person.bed} · <a href={`tel:${person.phone}`}>{person.phone}</a></small></span>
      <button className="text-button" onClick={async () => { if (window.confirm(`Release ${person.name} from this room?`)) { try { await mutate(`allocations/${person.id}/`, 'DELETE', undefined, 'Bed released.'); } catch (err) { window.alert(err.message); } } }}>Release</button>
    </div>)}</div>
    <div className="dialog-actions"><button className="button secondary" onClick={() => setDialog('edit')}><Pencil size={16} /> Edit room</button>
      <button className="button primary" disabled={!availableBeds.length || !residents.length} onClick={() => setDialog('assign')}><Plus size={16} /> Assign resident</button></div>
    {!residents.length && <p className="help-text">Add a resident before assigning a bed.</p>}
  </Modal>;
}

export function RoomMap({ rooms }) {
  const [floor, setFloor] = useState('all');
  const [selected, setSelected] = useState(null);
  const floors = [...new Set(rooms.map(room => room.floor))].sort((a, b) => a - b);
  const activeRoom = rooms.find(room => room.id === selected);
  return <section className="room-map">
    <div className="section-heading"><div><h2>Room map</h2><div className="plan-legend"><span><i className="legend-occupied" /> Occupied</span><span><i className="legend-available" /> Available</span></div></div>
      <label className="select-wrap"><span className="sr-only">Filter floors</span><select value={floor} onChange={e => setFloor(e.target.value)}>
        <option value="all">All floors</option>{floors.map(f => <option key={f} value={f}>Floor {f}</option>)}</select><ChevronDown size={15} /></label></div>
    {!rooms.length && <EmptyState title="No rooms yet">Add a room to start mapping your property.</EmptyState>}
    {floors.filter(f => floor === 'all' || String(f) === floor).map(f => {
      const floorRooms = rooms.filter(room => room.floor === f);
      const occupied = floorRooms.reduce((sum, room) => sum + room.occupants.length, 0);
      const capacity = floorRooms.reduce((sum, room) => sum + room.capacity, 0);
      return <div className="floor-section" key={f}>
      <div className="floor-heading"><strong>Floor <span className="floor-number">{String(f).padStart(2, '0')}</span></strong><span className="floor-rule" />
        <small className="floor-count">{occupied} / {capacity} beds</small></div>
      <div className="room-grid">{floorRooms.map(room => <RoomTile key={room.id} room={room} onClick={() => setSelected(room.id)} />)}</div>
    </div>; })}
    {activeRoom && <RoomDetails room={activeRoom} onClose={() => setSelected(null)} />}
  </section>;
}
