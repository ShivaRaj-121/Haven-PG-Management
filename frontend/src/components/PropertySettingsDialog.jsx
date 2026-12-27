import React, { useEffect, useState } from 'react';
import { AlertCircle, ImagePlus } from 'lucide-react';
import { Modal } from './Elements';

export function PropertySettingsDialog({ session, mutate, notify, onClose }) {
  const [name, setName] = useState(session.property);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [remove, setRemove] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!file) { setPreview(''); return; }
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function selectFile(event) {
    const selected = event.target.files?.[0];
    setError('');
    if (!selected) return;
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(selected.type) || selected.size > 2 * 1024 * 1024) {
      setError('Choose a PNG, JPEG or WebP image under 2 MB.');
      event.target.value = '';
      return;
    }
    setFile(selected); setRemove(false);
  }

  async function submit(event) {
    event.preventDefault(); setError(''); setBusy(true);
    try {
      if (name.trim() !== session.property) await mutate('property/', 'PATCH', { name: name.trim() });
      if (file) {
        const form = new FormData();
        form.append('logo', file);
        await mutate('property/logo/', 'POST', form);
      } else if (remove) await mutate('property/logo/', 'DELETE');
      notify('PG settings saved.');
      onClose();
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  }

  const image = preview || (!remove ? session.property_logo : '');
  return <Modal title="PG settings" onClose={() => { if (!busy) onClose(); }}>
    <form className="dialog-form" onSubmit={submit}>
      <label>PG name<input required maxLength={120} value={name} onChange={event => setName(event.target.value)} /></label>
      <div className="logo-settings">
        <strong>PG logo</strong>
        <div className="logo-preview">{image ? <img src={image} alt="PG logo preview" /> : <ImagePlus size={25} />}</div>
        <label>Choose image<input type="file" accept="image/png,image/jpeg,image/webp" onChange={selectFile} /></label>
        <small className="field-hint">PNG, JPEG or WebP, up to 2 MB.</small>
        {(file || session.property_logo) && !remove && <button type="button" className="button secondary" onClick={() => { setFile(null); setRemove(true); }}>Remove logo</button>}
      </div>
      {error && <div className="form-error" role="alert"><AlertCircle size={17} />{error}</div>}
      <div className="dialog-actions"><button type="button" className="button secondary" disabled={busy} onClick={onClose}>Cancel</button>
        <button className="button primary" disabled={busy}>{busy ? 'Saving…' : 'Save changes'}</button></div>
    </form>
  </Modal>;
}
