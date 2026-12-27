import React, { useState } from 'react';
import { Plus } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, FormDialog } from '../../components/Elements';
import { ManagementOnly } from './ManagementOnly';
import { RoomMap } from './RoomMap';
import { roomFields } from './managementConfig';

export function RoomsPage() {
  const { data, mutate } = useWorkspace();
  const [adding, setAdding] = useState(false);
  return <ManagementOnly><PageHeading title="Rooms" subtitle="Manage rooms, capacity and resident allocations."><button className="button primary" onClick={() => setAdding(true)}><Plus size={17} /> Add room</button></PageHeading>
    <RoomMap rooms={data.rooms} />{adding && <FormDialog title="Add room" fields={roomFields} initial={{ floor: 1, capacity: 2 }} onClose={() => setAdding(false)} submitLabel="Add room" onSubmit={v => mutate('rooms/', 'POST', v, 'Room added.')} />}</ManagementOnly>;
}
