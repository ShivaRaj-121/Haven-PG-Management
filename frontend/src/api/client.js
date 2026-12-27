const base = '/api/v1/';

function cookie(name) {
  return document.cookie.split('; ').find(part => part.startsWith(`${name}=`))?.split('=').slice(1).join('=') || '';
}

function errorMessage(data, fallback) {
  if (typeof data?.detail === 'string') return data.detail;
  if (Array.isArray(data)) return data.join(' ');
  if (data && typeof data === 'object') return Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(' ') : value}`).join(' · ');
  return fallback;
}

export async function api(path, options = {}) {
  const method = options.method || 'GET';
  const multipart = typeof FormData !== 'undefined' && options.body instanceof FormData;
  const response = await fetch(`${base}${path}`, {
    credentials: 'same-origin', ...options,
    headers: { ...(!multipart ? { 'Content-Type': 'application/json' } : {}), ...(method !== 'GET' ? { 'X-CSRFToken': decodeURIComponent(cookie('csrftoken')) } : {}), ...options.headers },
    body: options.body === undefined ? undefined : multipart ? options.body : JSON.stringify(options.body),
  });
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await response.json() : null;
  if (!response.ok) throw new Error(errorMessage(data, `Request failed (${response.status}). Please try again.`));
  return data;
}
