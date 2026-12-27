import React, { useState } from 'react';
import { Check, Send } from 'lucide-react';
import { useWorkspace } from '../../workspace';
import { PageHeading, EmptyState, FormDialog, money, dateLabel } from '../../components/Elements';
import { ManagementOnly } from './ManagementOnly';
import { currentMonth } from '../../utilities/formatters';
import { groupRentByMonth, monthLabel } from '../../utilities/rentLedger';

export function RentPage() {
  const { session, data, mutate } = useWorkspace();
  const [dialog, setDialog] = useState(null);
  const month = currentMonth(session.timezone);
  const [selectedMonth, setSelectedMonth] = useState(month);
  const groups = groupRentByMonth(data.rent);
  const months = [...new Set([month, ...groups.map(group => group.month)])].sort().reverse();
  const visible = selectedMonth === 'all' ? groups : groups.filter(group => group.month === selectedMonth);
  const totals = visible.reduce((sum, group) => ({ charged: sum.charged + group.charged, outstanding: sum.outstanding + group.outstanding }), { charged: 0, outstanding: 0 });
  return <ManagementOnly><PageHeading title="Rent ledger" subtitle="View rent charges and payments by month.">
    <button className="button secondary" onClick={async () => { try { const result = await mutate('rent/reminders/', 'POST'); window.alert(`${result.count} reminder(s) created. Reminders run during days 1–7.`); } catch (e) { window.alert(e.message); } }}><Send size={16} /> Send reminders</button>
  </PageHeading>
    <div className="filter-row ledger-filter"><label>Rent month<select value={selectedMonth} onChange={event => setSelectedMonth(event.target.value)}>
      {months.map(value => <option key={value} value={value}>{monthLabel(value)}{value === month ? ' (current)' : ''}</option>)}
      <option value="all">All months</option>
    </select></label></div>
    <div className="ledger-summary"><span><small>Charged</small><strong>{money(totals.charged)}</strong></span>
      <span><small>Collected</small><strong>{money(totals.charged - totals.outstanding)}</strong></span>
      <span><small>Outstanding</small><strong>{money(totals.outstanding)}</strong></span></div>
    {visible.map(group => <section className="ledger-month" key={group.month}>
      {selectedMonth === 'all' && <h2>{monthLabel(group.month)}</h2>}
      <div className="ledger-list">{group.charges.map(r => <article className="ledger-entry" key={r.id}><div className="data-row"><span className="row-main"><strong>{r.name}</strong><small>Room {r.room_number} · {monthLabel(group.month)}</small></span>
      <span className="ledger-amount"><strong>{money(r.balance)}</strong><small>of {money(r.amount)} charged</small></span>
      {Number(r.balance) > 0 ? <button className="button secondary compact" onClick={() => setDialog({ type: 'payment', charge: r })}>Record payment</button> : <span className="status status-solved"><Check size={14} /> Paid</span>}
      <button className="text-button" onClick={() => setDialog({ type: 'adjustment', charge: r })}>Adjust</button></div>
      {(r.payments.length > 0 || r.adjustments.length > 0) && <details className="ledger-history"><summary>Payment and adjustment history</summary>
        {r.payments.map((p, i) => <p key={`p${i}`}>Payment · {money(p.amount)} · {dateLabel(p.paid_at)}</p>)}
        {r.adjustments.map((a, i) => <p key={`a${i}`}>Adjustment · {money(a.amount)} · {a.reason} · {dateLabel(a.created_at)}</p>)}
      </details>}</article>)}</div>
    </section>)}
    {!visible.length && <EmptyState title="No rent charges for this month" />}
    {dialog && <FormDialog title={`${dialog.type === 'payment' ? 'Record payment' : 'Adjust rent'} · ${dialog.charge.name}`}
      fields={dialog.type === 'payment' ? [{ name: 'amount', label: 'Amount (₹)', type: 'number', min: '0.01', max: dialog.charge.balance, step: '0.01' }]
        : [{ name: 'amount', label: 'Adjustment (₹, negative for a reduction)', type: 'number', step: '0.01' }, { name: 'reason', label: 'Reason' }]}
      initial={dialog.type === 'payment' ? { amount: dialog.charge.balance } : {}} onClose={() => setDialog(null)}
      onSubmit={v => mutate(`rent/${dialog.type}/`, 'POST', { ...v, charge: dialog.charge.id }, dialog.type === 'payment' ? 'Payment recorded.' : 'Rent adjusted.')} />}
  </ManagementOnly>;
}
