/*
 * ABCPet · mapa de SuperAmigos
 * Leaflet + MarkerCluster. Uso:
 *   const m = ABCMap.create(elemento, superamigos, {onSelect, onArea, onLocate, favoritos});
 *   m.setHosts(lista) · m.highlight(id, true) · m.focus(id) · m.fit() · m.flyToComuna('Vitacura') · m.locate()
 * Las coordenadas ya vienen aproximadas desde el servidor (privacidad del cuidador).
 */
(function (w) {
  'use strict';

  var COMUNAS = {
    'las condes': [-33.4085, -70.5676], 'vitacura': [-33.3897, -70.5766], 'lo barnechea': [-33.3515, -70.5175],
    'providencia': [-33.4314, -70.6093], 'ñuñoa': [-33.4569, -70.5966], 'la reina': [-33.4449, -70.5405],
    'maipú': [-33.5110, -70.7580], 'santiago': [-33.4489, -70.6693], 'peñalolén': [-33.4858, -70.5329]
  };
  var SANTIAGO = [-33.4189, -70.5930];
  var UNIDAD = { hospedaje: 'noche', cuidado_casa: 'noche', visitas: 'visita', guarderia: 'día', paseos: 'paseo', entrenamiento: 'sesión' };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function clp(n) { return n == null ? '' : '$' + Math.round(n).toLocaleString('es-CL'); }
  function iniciales(nombre) {
    return (nombre || 'AB').split(/\s+/).filter(Boolean).slice(0, 2).map(function (p) { return p[0]; }).join('').toUpperCase();
  }
  // Degradado propio y estable por SuperAmigo, para cuando no hay foto (o no carga).
  var PALETA = [['#FF8FA3', '#FF385C'], ['#FFB86B', '#FF6A3D'], ['#B79CFF', '#7C3AED'], ['#5EEAD4', '#0E9F94'],
    ['#93C5FD', '#3B6FF6'], ['#FCD34D', '#F59E0B'], ['#F9A8D4', '#DB2777'], ['#86EFAC', '#16A34A']];
  function grad(id) { var p = PALETA[Math.abs(Number(id) || 0) % PALETA.length]; return 'linear-gradient(135deg,' + p[0] + ',' + p[1] + ')'; }

  // Fotos: solo se muestran si cargan de verdad (evita íconos rotos y textos alternativos).
  var fotoOk = {};
  function probarFoto(url) {
    if (!url) return Promise.resolve(false);
    if (fotoOk[url] !== undefined) return Promise.resolve(fotoOk[url]);
    return new Promise(function (res) {
      var im = new Image();
      im.onload = function () { fotoOk[url] = im.naturalWidth > 1; res(fotoOk[url]); };
      im.onerror = function () { fotoOk[url] = false; res(false); };
      im.src = url;
    });
  }
  function fotoValida(h) { return h && h.foto_url && fotoOk[h.foto_url] === true ? h.foto_url : null; }
  function probarTodas(lista) {
    return Promise.all((lista || []).map(function (h) { return probarFoto(h.foto_url); }));
  }

  function soportaWebGL() {
    try { var c = document.createElement('canvas'); return !!(w.WebGLRenderingContext && (c.getContext('webgl') || c.getContext('experimental-webgl'))); }
    catch (e) { return false; }
  }
  function capaBase(map) {
    // Mapa vectorial de OpenFreeMap (gratis, sin API key). Respaldo: teselas de OpenStreetMap.
    if (L.maplibreGL && w.maplibregl && soportaWebGL()) {
      var gl = L.maplibreGL({
        style: 'https://tiles.openfreemap.org/styles/positron',
        attribution: '<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> · &copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'
      }).addTo(map);
      try {
        var m = gl.getMaplibreMap();
        m.on('load', function () {
          // toque cálido: agua celeste, parques verdes suaves
          var set = function (layer, prop, val) { try { if (m.getLayer(layer)) m.setPaintProperty(layer, prop, val); } catch (e) {} };
          set('water', 'fill-color', '#CFE6F5');
          set('park', 'fill-color', '#DDF0DC');
          set('landuse_park', 'fill-color', '#DDF0DC');
          set('landcover_wood', 'fill-color', '#DDF0DC');
        });
      } catch (e) {}
      return gl;
    }
    return L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);
  }
  function distanciaKm(a, b) {
    var R = 6371, r = Math.PI / 180;
    var dLat = (b[0] - a[0]) * r, dLng = (b[1] - a[1]) * r;
    var x = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin(dLng / 2) * Math.sin(dLng / 2);
    return 2 * R * Math.asin(Math.sqrt(x));
  }
  function precioDe(h, servicio) {
    if (servicio) {
      var s = (h.servicios || []).filter(function (x) { return x.tipo === servicio; })[0];
      if (s) return { precio: s.precio, unidad: s.unidad || UNIDAD[s.tipo] };
    }
    var min = null;
    (h.servicios || []).forEach(function (x) { if (min === null || x.precio < min.precio) min = { precio: x.precio, unidad: x.unidad || UNIDAD[x.tipo] }; });
    return min;
  }

  function popupHtml(h, servicio) {
    var p = precioDe(h, servicio);
    var f = fotoValida(h);
    var foto = f
      ? '<img src="' + esc(f) + '" alt="">'
      : '<div style="position:absolute;inset:0;display:grid;place-items:center;background:' + grad(h.user_id) + '">' +
        '<span style="width:64px;height:64px;border-radius:99px;display:grid;place-items:center;background:rgba(255,255,255,.25);border:1px solid rgba(255,255,255,.45);color:#fff;font-weight:800;font-size:22px">' +
        esc(iniciales(h.nombre)) + '</span></div>';
    var chips = (h.servicios || []).slice(0, 3).map(function (s) { return '<span>' + esc(s.nombre) + '</span>'; }).join('');
    return '<div class="abc-pop">' +
      '<div class="ph">' + foto + (h.es_ejemplo ? '<span class="badge" style="background:rgba(24,20,35,.82);color:#fff">Perfil de ejemplo</span>' : '<span class="badge">✓ Verificado</span>') + '</div>' +
      '<div class="bd">' +
      '<div class="nm"><span>' + esc(h.nombre) + '</span></div>' +
      '<div class="sub">📍 ' + esc(h.comuna) + (h.anos_experiencia ? ' · ' + esc(h.anos_experiencia) + ' años de experiencia' : '') + '</div>' +
      '<div class="chips">' + chips + '</div>' +
      '<div class="row"><div class="pr">' + (p ? 'Desde ' + clp(p.precio) + ' <small>/ ' + esc(p.unidad) + '</small>' : '') + '</div>' +
      '<a class="go" href="/host/' + encodeURIComponent(h.user_id) + '/">Ver perfil</a></div>' +
      '<div class="aprox">◌ Ubicación aproximada por privacidad</div>' +
      '</div></div>';
  }

  function create(el, hosts, opts) {
    opts = opts || {};
    if (!el || !w.L) return null;
    var host = typeof el === 'string' ? document.getElementById(el) : el;
    host.classList.add('abc-map');

    var map = L.map(host, {
      zoomControl: false, scrollWheelZoom: opts.scrollWheelZoom !== false, tap: true,
      zoomSnap: 0.5, minZoom: 9, maxZoom: 17, attributionControl: true
    }).setView(SANTIAGO, 12);
    L.control.zoom({ position: 'bottomright' }).addTo(map);
    capaBase(map);

    var cluster = (L.markerClusterGroup ? L.markerClusterGroup({
      showCoverageOnHover: false, maxClusterRadius: 44, spiderfyOnMaxZoom: true, zoomToBoundsOnClick: true,
      disableClusteringAtZoom: 15,
      iconCreateFunction: function (c) {
        return L.divIcon({ className: 'abc-pin-wrap', iconSize: [46, 46],
          html: '<div class="abc-cluster"><div>' + c.getChildCount() + '<small>amigos</small></div></div>' });
      }
    }) : L.layerGroup());
    map.addLayer(cluster);

    var markers = {}, datos = {}, area = null, yo = null, servicioActivo = '', seleccionado = null;
    var favs = opts.favoritos || function () { return false; };

    function pinHtml(h) {
      var p = precioDe(h, servicioActivo);
      var f = fotoValida(h);
      var avatar = f
        ? '<img src="' + esc(f) + '" alt="">'
        : '<span class="ini" style="background:' + grad(h.user_id) + ';color:#fff">' + esc(iniciales(h.nombre)) + '</span>';
      return '<div class="abc-pin' + (favs(h.user_id) ? ' is-fav' : '') + (seleccionado === h.user_id ? ' is-on' : '') +
        '" data-pin="' + h.user_id + '">' + avatar + '<b>' + (p ? clp(p.precio) : 'Ver') + '</b></div>';
    }

    function render(lista, fit) {
      cluster.clearLayers();
      markers = {}; datos = {};
      (lista || []).forEach(function (h) {
        if (h.latitude == null || h.longitude == null) return;
        datos[h.user_id] = h;
        var m = L.marker([h.latitude, h.longitude], {
          icon: L.divIcon({ className: 'abc-pin-wrap', html: pinHtml(h), iconSize: null }),
          riseOnHover: true, keyboard: true, title: h.nombre
        });
        m.bindPopup(function () { return popupHtml(h, servicioActivo); }, { maxWidth: 260, minWidth: 260, autoPanPadding: [40, 40] });
        m.on('click', function () { seleccionar(h.user_id, false); if (opts.onSelect) opts.onSelect(h.user_id); });
        m.on('mouseover', function () { if (opts.onHover) opts.onHover(h.user_id, true); });
        m.on('mouseout', function () { if (opts.onHover) opts.onHover(h.user_id, false); });
        markers[h.user_id] = m;
        cluster.addLayer(m);
      });
      if (fit !== false) ajustar();
    }

    function pinEl(id) { return host.querySelector('[data-pin="' + id + '"]'); }

    function seleccionar(id, abrir) {
      if (seleccionado != null) { var prev = pinEl(seleccionado); if (prev) prev.classList.remove('is-on'); }
      seleccionado = id;
      var h = datos[id], m = markers[id];
      if (area) { map.removeLayer(area); area = null; }
      if (!h || !m) return;
      area = L.circle([h.latitude, h.longitude], {
        radius: 420, color: '#FF385C', weight: 1.5, dashArray: '5 6', fillColor: '#FF385C', fillOpacity: 0.08, interactive: false
      }).addTo(map);
      var show = function () {
        var el = pinEl(id); if (el) el.classList.add('is-on');
        if (abrir) m.openPopup();
      };
      if (cluster.zoomToShowLayer) cluster.zoomToShowLayer(m, show); else show();
    }

    function ajustar() {
      var pts = Object.keys(datos).map(function (k) { return [datos[k].latitude, datos[k].longitude]; });
      if (yo) pts.push(yo.getLatLng());
      if (pts.length === 1) map.setView(pts[0], 14);
      else if (pts.length) map.fitBounds(pts, { paddingTopLeft: [56, 64], paddingBottomRight: [84, 56], maxZoom: 14 });
    }

    // ---- controles: cerca de mí + ajustar
    var Ctrl = L.Control.extend({
      options: { position: 'topright' },
      onAdd: function () {
        var d = L.DomUtil.create('div', 'abc-ctrl');
        d.innerHTML = '<button type="button" data-a="loc" title="Cerca de mí" aria-label="Cerca de mí"><i class="fas fa-location-crosshairs"></i></button>' +
          '<button type="button" data-a="fit" title="Ver todos" aria-label="Ver todos los SuperAmigos"><i class="fas fa-expand"></i></button>';
        L.DomEvent.disableClickPropagation(d);
        d.addEventListener('click', function (e) {
          var b = e.target.closest('button'); if (!b) return;
          if (b.dataset.a === 'fit') ajustar();
          if (b.dataset.a === 'loc') api.locate();
        });
        return d;
      }
    });
    map.addControl(new Ctrl());

    var legend = document.createElement('div');
    legend.className = 'abc-legend';
    legend.innerHTML = '<i class="fas fa-shield-heart" style="color:#FF385C"></i> Ubicaciones aproximadas';
    host.appendChild(legend);

    // ---- "Buscar en esta zona"
    var areaBtn = null, moviendoPorCodigo = false;
    if (opts.onArea) {
      areaBtn = document.createElement('button');
      areaBtn.type = 'button';
      areaBtn.className = 'abc-area-btn';
      areaBtn.innerHTML = '<i class="fas fa-magnifying-glass-location"></i> Buscar en esta zona';
      host.appendChild(areaBtn);
      areaBtn.addEventListener('click', function () {
        var b = map.getBounds();
        var ids = Object.keys(datos).filter(function (k) { return b.contains([datos[k].latitude, datos[k].longitude]); }).map(Number);
        areaBtn.classList.remove('show');
        opts.onArea(ids);
      });
      // Solo cuando la persona mueve el mapa (arrastre, rueda, pellizco o botones de zoom).
      var porUsuario = false;
      ['wheel', 'touchstart', 'mousedown'].forEach(function (ev) {
        host.addEventListener(ev, function (e) { if (!e.target.closest('.abc-area-btn,.abc-ctrl,.leaflet-popup')) porUsuario = true; }, { passive: true });
      });
      map.on('dragstart', function () { porUsuario = true; });
      map.on('moveend', function () {
        if (porUsuario && !moviendoPorCodigo) areaBtn.classList.add('show');
        porUsuario = false;
      });
    }
    function mover(fn) { moviendoPorCodigo = true; fn(); setTimeout(function () { moviendoPorCodigo = false; }, 900); }

    var api = {
      map: map,
      setHosts: function (lista, o) { var f = !o || o.fit !== false; mover(function () { render(lista, f); }); },
      setServicio: function (s) { servicioActivo = s || ''; Object.keys(markers).forEach(function (id) { markers[id].setIcon(L.divIcon({ className: 'abc-pin-wrap', html: pinHtml(datos[id]), iconSize: null })); }); },
      refreshFavs: function () { api.setServicio(servicioActivo); },
      highlight: function (id, on) { var el = pinEl(id); if (el) el.classList.toggle('is-hot', !!on); },
      focus: function (id) { mover(function () { seleccionar(Number(id), true); }); },
      fit: function () { mover(ajustar); },
      flyToComuna: function (nombre) {
        var c = COMUNAS[(nombre || '').toLowerCase()];
        if (c) mover(function () { map.flyTo(c, 14, { duration: 0.9 }); });
      },
      invalidate: function () { setTimeout(function () { map.invalidateSize(); }, 60); },
      locate: function () {
        var btn = host.querySelector('[data-a="loc"]');
        return new Promise(function (res, rej) {
          if (!navigator.geolocation) { rej(new Error('Tu navegador no permite ubicación.')); return; }
          if (btn) btn.classList.add('is-busy');
          navigator.geolocation.getCurrentPosition(function (pos) {
            if (btn) btn.classList.remove('is-busy');
            var ll = [pos.coords.latitude, pos.coords.longitude];
            if (yo) map.removeLayer(yo);
            yo = L.marker(ll, { icon: L.divIcon({ className: 'abc-pin-wrap', html: '<div class="abc-me" title="Tú"></div>', iconSize: null }), interactive: false, zIndexOffset: 1000 }).addTo(map);
            mover(function () { map.flyTo(ll, 13, { duration: 0.9 }); });
            if (opts.onLocate) opts.onLocate(ll);
            res(ll);
          }, function (err) {
            if (btn) btn.classList.remove('is-busy');
            rej(new Error(err && err.code === 1 ? 'Permite el acceso a tu ubicación para ver quién está más cerca.' : 'No pudimos obtener tu ubicación.'));
          }, { enableHighAccuracy: false, timeout: 9000, maximumAge: 600000 });
        });
      }
    };

    render(hosts, true);
    probarTodas(hosts).then(function () { if (Object.keys(datos).length) api.setServicio(servicioActivo); });
    return api;
  }

  w.ABCMap = { create: create, clp: clp, esc: esc, distanciaKm: distanciaKm, precioDe: precioDe, COMUNAS: COMUNAS,
    iniciales: iniciales, grad: grad, probarTodas: probarTodas, fotoValida: fotoValida, capaBase: capaBase, probarFoto: probarFoto };
})(window);
