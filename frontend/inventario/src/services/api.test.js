import assert from 'node:assert/strict';
import test from 'node:test';

import { apiUrl, download, request, SESSION_KEY } from './api.js';

test('apiUrl conserva ruta y omite filtros vacíos', () => {
  const url = apiUrl('/api/stock/por-categoria/', { categoria_id: 'cat-1', texto: '' }, 'http://localhost:8000');
  assert.equal(url.toString(), 'http://localhost:8000/api/stock/por-categoria/?categoria_id=cat-1');
});

test('request serializa JSON y devuelve la respuesta', async (t) => {
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async (url, options) => {
    assert.equal(url.toString(), 'http://localhost:8000/api/prendas/');
    assert.equal(options.method, 'POST');
    assert.equal(options.headers['Content-Type'], 'application/json');
    assert.equal(options.body, '{"nombre":"Lino"}');
    return new Response('{"id":"1"}', { status: 201, headers: { 'content-type': 'application/json' } });
  };
  assert.deepEqual(await request('/api/prendas/', { method: 'POST', body: { nombre: 'Lino' }, baseUrl: 'http://localhost:8000' }), { id: '1' });
});

test('request normaliza errores de validación', async (t) => {
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async () => new Response('{"detalle":{"monto":["Valor inválido"]}}', { status: 400, headers: { 'content-type': 'application/json' } });
  await assert.rejects(
    request('/api/pagos/', { baseUrl: 'http://localhost:8000' }),
    (error) => error.status === 400 && error.message === 'monto: Valor inválido',
  );
});

test('request devuelve el contenido de una respuesta de texto', async (t) => {
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async () => new Response('Reporte listo', {
    headers: { 'content-type': 'text/plain' },
  });

  assert.equal(await request('/api/reportes/estado/'), 'Reporte listo');
});

test('request conserva el FormData y devuelve null para HTTP 204', async (t) => {
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  const body = new FormData();
  body.append('nombre', 'Lino');
  globalThis.fetch = async (_url, options) => {
    assert.equal(options.body, body);
    assert.equal(options.headers['Content-Type'], undefined);
    return new Response(null, { status: 204 });
  };

  const result = await request('/api/prendas/', { method: 'POST', body });

  assert.equal(result, null);
});

test('download devuelve blob y nombre de Content-Disposition', async (t) => {
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async () => new Response('archivo', {
    headers: { 'content-disposition': 'attachment; filename="reporte.xlsx"' },
  });
  const result = await download('/api/stock/reporte/', { baseUrl: 'http://localhost:8000' });
  assert.equal(result.filename, 'reporte.xlsx');
  assert.equal(await result.blob.text(), 'archivo');
});

function fakeWindow(t, session) {
  const store = new Map([[SESSION_KEY, JSON.stringify(session)]]);
  const original = globalThis.window;
  globalThis.window = {
    location: { origin: 'http://localhost:8000' },
    localStorage: {
      getItem: (key) => store.get(key) ?? null,
      setItem: (key, value) => store.set(key, value),
      removeItem: (key) => store.delete(key),
    },
    dispatchEvent: () => true,
  };
  t.after(() => { globalThis.window = original; });
  return store;
}

test('request renueva el JWT vencido y reintenta una vez', async (t) => {
  const store = fakeWindow(t, { token: 'acceso-viejo', refresh: 'renovacion' });
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push([url.pathname, options.headers.Authorization, options.body]);
    if (url.pathname === '/api/auth/refresh/') {
      return new Response('{"token":"acceso-nuevo","access":"acceso-nuevo"}', { headers: { 'content-type': 'application/json' } });
    }
    if (options.headers.Authorization === 'Bearer acceso-viejo') return new Response(null, { status: 401 });
    return new Response('{"ok":true}', { headers: { 'content-type': 'application/json' } });
  };

  assert.deepEqual(await request('/api/auth/perfil/'), { ok: true });
  assert.deepEqual(calls, [
    ['/api/auth/perfil/', 'Bearer acceso-viejo', undefined],
    ['/api/auth/refresh/', undefined, '{"refresh":"renovacion"}'],
    ['/api/auth/perfil/', 'Bearer acceso-nuevo', undefined],
  ]);
  assert.equal(JSON.parse(store.get(SESSION_KEY)).token, 'acceso-nuevo');
});

test('request cierra la sesión si la renovación también falla', async (t) => {
  const store = fakeWindow(t, { token: 'acceso-viejo', refresh: 'renovacion-revocada' });
  const originalFetch = globalThis.fetch;
  t.after(() => { globalThis.fetch = originalFetch; });
  globalThis.fetch = async () => new Response('{"error":"La sesion fue cerrada"}', { status: 401, headers: { 'content-type': 'application/json' } });

  await assert.rejects(request('/api/auth/perfil/'), (error) => error.status === 401);
  assert.equal(store.has(SESSION_KEY), false);
});
