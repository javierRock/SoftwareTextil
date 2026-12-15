import assert from 'node:assert/strict';
import { describe, test } from 'node:test';

import { apiUrl, download, request } from './api.js';

describe('Cliente HTTP', () => {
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
});
