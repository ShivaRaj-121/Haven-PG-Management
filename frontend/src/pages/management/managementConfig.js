export const isManagement = role => ['owner', 'manager'].includes(role);
export const memberFields = [
  { name: 'first_name', label: 'First name' }, { name: 'last_name', label: 'Last name', required: false },
  { name: 'email', label: 'Email address', type: 'email', maxLength: 150, hint: 'Used for sign-in and password resets.' }, { name: 'phone', label: 'Phone number', type: 'tel' },
  { name: 'password', label: 'Password', type: 'password' },
];
export const roomFields = [
  { name: 'number', label: 'Room number' }, { name: 'floor', label: 'Floor', type: 'number', min: 0 },
  { name: 'capacity', label: 'Number of beds', type: 'number', min: 1 },
  { name: 'monthly_rent', label: 'Monthly rent per resident (₹)', type: 'number', min: 0, step: '0.01' },
];

