import React, { useId, useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';

export function PasswordField({ label, ...inputProps }) {
  const id = useId();
  const [visible, setVisible] = useState(false);
  const action = `${visible ? 'Hide' : 'Show'} ${label.toLowerCase()}`;

  return <div className="password-field">
    <label htmlFor={id}>{label}</label>
    <div className="password-input-wrap">
      <input {...inputProps} id={id} type={visible ? 'text' : 'password'} />
      <button type="button" className="password-toggle" aria-label={action} title={action}
        aria-pressed={visible} onClick={() => setVisible(!visible)}>
        {visible ? <EyeOff size={19} /> : <Eye size={19} />}
      </button>
    </div>
  </div>;
}
