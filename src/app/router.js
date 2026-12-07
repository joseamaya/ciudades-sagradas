// Rutas por hash: #/ (atlas) y #/ciudad/<id>.
export function parseRoute(hash = '') {
  const [section, id] = hash.replace(/^#\/?/, '').split('/');
  return { section: section || 'catalog', id: id || null };
}
