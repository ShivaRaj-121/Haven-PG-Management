import React, { useState } from 'react';
import { Plus, ArrowLeftRight } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, FormDialog } from '../../components/Elements';
import { MealTable, days, slots } from '../../components/MealTable';

const management = role => ['owner', 'manager'].includes(role);

export function FoodPage() {
  const { session, data, mutate } = useWorkspace();
  const [dialog, setDialog] = useState(null);
  const canManage = management(session.user.role);
  const canExchange = canManage || session.user.role === 'cook';
  const options = data.food.map(m => ({ value: m.id, label: `${days[m.weekday]} · ${m.slot} · ${m.food}` }));
  return <><PageHeading title="Weekly food menu" subtitle={canExchange ? 'Plan meals and exchange food between slots.' : 'View the meals scheduled for this week.'}>
    {canExchange && <button className="button secondary" disabled={data.food.length < 2} onClick={() => setDialog('exchange')}><ArrowLeftRight size={17} /> Exchange meals</button>}
    {canManage && <button className="button primary" onClick={() => setDialog('new')}><Plus size={17} /> Add meal</button>}</PageHeading>
    <MealTable meals={data.food} onEdit={canManage ? setDialog : undefined} />
    {dialog === 'exchange' && <FormDialog title="Exchange meal names" fields={[{ name: 'first', label: 'First meal', type: 'select', options }, { name: 'second', label: 'Second meal', type: 'select', options }]}
      onClose={() => setDialog(null)} submitLabel="Exchange" onSubmit={v => mutate('food-menu/exchange/', 'POST', v, 'Meal names exchanged.')} />}
    {dialog && dialog !== 'exchange' && <FormDialog title={dialog === 'new' ? 'Add meal' : 'Edit meal'}
      initial={dialog === 'new' ? {} : dialog} fields={dialog === 'new' ? [
        { name: 'weekday', label: 'Day', type: 'select', options: days.map((d, i) => ({ value: i, label: d })) },
        { name: 'slot', label: 'Meal slot', type: 'select', options: slots.map(s => ({ value: s, label: s })) }, { name: 'food', label: 'Food name' },
      ] : [{ name: 'food', label: 'Food name' }]}
      onClose={() => setDialog(null)} onSubmit={v => mutate(dialog === 'new' ? 'food-menu/' : `food-menu/${dialog.id}/`, dialog === 'new' ? 'POST' : 'PATCH', v, 'Meal saved.')} />}
  </>;
}
