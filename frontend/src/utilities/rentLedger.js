export function groupRentByMonth(charges) {
  const months = new Map();
  for (const charge of charges) {
    const month = charge.month.slice(0, 7);
    if (!months.has(month)) months.set(month, { month, charges: [], charged: 0, outstanding: 0 });
    const group = months.get(month);
    group.charges.push(charge);
    group.charged += Number(charge.amount);
    group.outstanding += Number(charge.balance);
  }
  return [...months.values()].sort((a, b) => b.month.localeCompare(a.month));
}

export function monthLabel(month) {
  return new Intl.DateTimeFormat('en-IN', { month: 'long', year: 'numeric', timeZone: 'UTC' })
    .format(new Date(`${month}-01T12:00:00Z`));
}
