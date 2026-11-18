from django.http import Http404, HttpResponse, HttpResponseNotModified
from django.views.decorators.http import require_GET

from .models import ArchivoMedia
from .storage import es_publico


@require_GET
def servir_media(request, nombre):
    """Entrega un archivo guardado en Kilby. Las fotos públicas se cachean; los documentos privados
    (cédulas, antecedentes, comprobantes, tickets…) solo los ve quien los subió o el staff."""
    if '..' in nombre or nombre.startswith('/'):
        raise Http404
    meta = ArchivoMedia.objects.filter(nombre=nombre).values('id', 'tipo', 'sha256', 'subido_por_id').first()
    if meta is None:
        raise Http404

    publico = es_publico(nombre)
    if not publico:
        u = request.user
        if not u.is_authenticated or not (u.is_staff or u.id == meta['subido_por_id']):
            raise Http404  # 404 y no 403: no confirmamos que el archivo exista

    etag = f'"{meta["sha256"]}"' if meta['sha256'] else None
    if etag and request.headers.get('If-None-Match') == etag:
        resp = HttpResponseNotModified()
    else:
        contenido = ArchivoMedia.objects.filter(id=meta['id']).values_list('contenido', flat=True).first()
        resp = HttpResponse(bytes(contenido), content_type=meta['tipo'] or 'application/octet-stream')
        resp['Content-Length'] = str(len(contenido))
    if etag:
        resp['ETag'] = etag
    resp['Cache-Control'] = 'public, max-age=86400, stale-while-revalidate=604800' if publico else 'private, no-store'
    resp['X-Content-Type-Options'] = 'nosniff'
    if not publico:
        resp['Content-Disposition'] = 'inline'
    return resp
