// Función limpia para mostrar detalle de cotización
window.mostrarDetalleCotizacionModal = function(data) {
    const contentDiv = document.getElementById('detalle-cotizacion-content');
    
    // Determinar colores según estado
    const pagado = data.cotizacion.estado_pago === 'pagado';
    const colorEstado = pagado ? '#10b981' : '#f59e0b';
    const bgEstado = pagado ? '#d1fae5' : '#fef3c7';
    const textEstado = pagado ? '#065f46' : '#92400e';
    
    // Construir HTML
    let html = '<div style="display:flex;flex-direction:column;gap:1.5rem">';
    
    // Header
    html += '<div style="display:flex;justify-content:space-between;align-items:center;padding:1.5rem;background:linear-gradient(135deg,#f8fafc,#f1f5f9);border-radius:12px;border:2px solid #e2e8f0">';
    html += '<div style="display:flex;gap:2rem;align-items:center">';
    html += '<div><div style="font-size:10px;color:#94a3b8;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px">Cotización</div>';
    html += '<div style="font-size:24px;font-weight:900;color:#E41E26">#' + data.cotizacion.id + '</div></div>';
    html += '<div style="width:2px;height:50px;background:linear-gradient(180deg,#cbd5e1,#e2e8f0)"></div>';
    html += '<div><div style="font-size:10px;color:#94a3b8;font-weight:600;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px">Solicitud</div>';
    html += '<div style="font-size:24px;font-weight:900;color:#475569">#' + data.solicitud.id + '</div></div></div>';
    html += '<span style="padding:8px 20px;background:' + bgEstado + ';color:' + textEstado + ';border-radius:50px;font-size:13px;font-weight:800;text-transform:uppercase;letter-spacing:1px;border:2px solid ' + colorEstado + '">';
    html += '<i class="fas fa-' + (pagado ? 'check-circle' : 'clock') + '"></i> ' + data.cotizacion.estado_pago + '</span></div></div>';
    
    // Cliente y SuperAmigo
    html += '<div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem">';
    // Cliente
    html += '<div style="background:linear-gradient(135deg,#eff6ff,#dbeafe);padding:1.5rem;border-radius:12px;border:2px solid #3b82f6">';
    html += '<div style="display:flex;align-items:center;gap:12px;margin-bottom:1rem">';
    html += '<div style="width:40px;height:40px;background:linear-gradient(135deg,#3b82f6,#2563eb);border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 6px rgba(59,130,246,0.3)">';
    html += '<i class="fas fa-user" style="color:#fff;font-size:16px"></i></div>';
    html += '<div style="font-size:11px;font-weight:800;color:#1e40af;text-transform:uppercase;letter-spacing:1px">Cliente</div></div>';
    html += '<div style="font-size:18px;font-weight:800;color:#1e3a8a;margin-bottom:0.75rem">' + data.cliente.nombre + '</div>';
    html += '<div style="font-size:13px;color:#1e40af;margin-bottom:6px"><i class="fas fa-envelope" style="width:18px;color:#3b82f6"></i> ' + data.cliente.email + '</div>';
    html += '<div style="font-size:13px;color:#1e40af"><i class="fas fa-phone" style="width:18px;color:#3b82f6"></i> ' + data.cliente.telefono + '</div></div>';
    // SuperAmigo
    html += '<div style="background:linear-gradient(135deg,#fee2e2,#fecaca);padding:1.5rem;border-radius:12px;border:2px solid #E41E26">';
    html += '<div style="display:flex;align-items:center;gap:12px;margin-bottom:1rem">';
    html += '<div style="width:40px;height:40px;background:linear-gradient(135deg,#E41E26,#b91c1c);border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 6px rgba(228,30,38,0.3)">';
    html += '<i class="fas fa-star" style="color:#fff;font-size:16px"></i></div>';
    html += '<div style="font-size:11px;font-weight:800;color:#991b1b;text-transform:uppercase;letter-spacing:1px">SuperAmigo</div></div>';
    html += '<div style="font-size:18px;font-weight:800;color:#7f1d1d;margin-bottom:0.75rem">' + data.superamigo.nombre + '</div>';
    html += '<div style="font-size:13px;color:#991b1b;margin-bottom:6px"><i class="fas fa-envelope" style="width:18px;color:#E41E26"></i> ' + data.superamigo.email + '</div>';
    html += '<div style="font-size:13px;color:#991b1b"><i class="fas fa-phone" style="width:18px;color:#E41E26"></i> ' + data.superamigo.telefono + '</div></div></div>';
    
    // Servicio
    html += '<div style="background:#fff;padding:1.5rem;border-radius:12px;border:2px solid #e2e8f0">';
    html += '<div style="font-size:13px;font-weight:800;color:#1e293b;margin-bottom:1.25rem;display:flex;align-items:center;gap:10px">';
    html += '<i class="fas fa-calendar-check" style="color:#10b981;font-size:18px"></i>';
    html += '<span style="text-transform:uppercase;letter-spacing:1px">Detalles del Servicio</span></div>';
    html += '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:1.5rem">';
    html += '<div><div style="font-size:10px;color:#94a3b8;margin-bottom:6px;text-transform:uppercase;font-weight:600">Tipo</div>';
    html += '<div style="font-size:16px;font-weight:700;color:#0f172a;text-transform:capitalize">' + data.solicitud.servicio_tipo + '</div></div>';
    html += '<div><div style="font-size:10px;color:#94a3b8;margin-bottom:6px;text-transform:uppercase;font-weight:600">Inicio</div>';
    html += '<div style="font-size:16px;font-weight:700;color:#0f172a">' + data.solicitud.fecha_inicio + '</div></div>';
    html += '<div><div style="font-size:10px;color:#94a3b8;margin-bottom:6px;text-transform:uppercase;font-weight:600">Fin</div>';
    html += '<div style="font-size:16px;font-weight:700;color:#0f172a">' + data.solicitud.fecha_fin + '</div></div>';
    html += '<div><div style="font-size:10px;color:#94a3b8;margin-bottom:6px;text-transform:uppercase;font-weight:600">Noches</div>';
    html += '<div style="font-size:16px;font-weight:700;color:#0f172a">' + data.montos.numero_noches + '</div></div></div></div>';
    
    // Desglose Financiero
    html += '<div style="background:linear-gradient(135deg,#ecfdf5,#d1fae5);padding:1.75rem;border-radius:12px;border:3px solid #10b981">';
    html += '<h4 style="margin:0 0 1.5rem 0;color:#065f46;font-size:16px;font-weight:900;text-transform:uppercase;letter-spacing:1px;display:flex;align-items:center;gap:10px">';
    html += '<i class="fas fa-calculator" style="font-size:20px"></i> Desglose Financiero</h4>';
    
    html += '<div style="background:#fff;padding:1.5rem;border-radius:10px;margin-bottom:1.25rem;box-shadow:0 2px 4px rgba(0,0,0,0.05)">';
    html += '<table style="width:100%;border-collapse:collapse">';
    html += '<tr style="border-bottom:1px solid #f1f5f9"><td style="padding:10px 0;color:#64748b;font-size:14px"><i class="fas fa-moon" style="color:#3b82f6;width:20px"></i> ' + data.montos.numero_noches + ' noches × $' + data.montos.precio_por_noche.toLocaleString('es-CL') + '</td>';
    html += '<td style="padding:10px 0;text-align:right;font-weight:700;color:#0f172a;font-size:15px">$' + data.montos.subtotal_noches.toLocaleString('es-CL') + '</td></tr>';
    
    if (data.montos.horas_adicionales > 0) {
        html += '<tr style="border-bottom:1px solid #f1f5f9"><td style="padding:10px 0;color:#64748b;font-size:14px"><i class="fas fa-clock" style="color:#8b5cf6;width:20px"></i> ' + data.montos.horas_adicionales.toFixed(2) + ' horas adicionales</td>';
        html += '<td style="padding:10px 0;text-align:right;font-weight:700;color:#0f172a;font-size:15px">$' + data.montos.precio_horas_adicionales.toLocaleString('es-CL') + '</td></tr>';
    }
    
    if (data.montos.descuento > 0) {
        html += '<tr style="border-bottom:1px solid #f1f5f9"><td style="padding:10px 0;color:#f59e0b;font-size:14px"><i class="fas fa-tag" style="color:#f59e0b;width:20px"></i> Descuento</td>';
        html += '<td style="padding:10px 0;text-align:right;font-weight:700;color:#f59e0b;font-size:15px">-$' + data.montos.descuento.toLocaleString('es-CL') + '</td></tr>';
    }
    
    html += '<tr style="border-bottom:2px solid #e2e8f0"><td style="padding:10px 0;color:#64748b;font-size:14px"><i class="fas fa-file-invoice" style="color:#64748b;width:20px"></i> Tarifa administrativa</td>';
    html += '<td style="padding:10px 0;text-align:right;font-weight:700;color:#0f172a;font-size:15px">$' + data.montos.tarifa_admin.toLocaleString('es-CL') + '</td></tr></table></div>';
    
    // Total Cliente
    html += '<div style="background:linear-gradient(135deg,#E41E26,#b91c1c);padding:1.5rem;border-radius:10px;margin-bottom:1.25rem;text-align:center;box-shadow:0 4px 8px rgba(228,30,38,0.3)">';
    html += '<div style="display:flex;align-items:center;justify-content:center;gap:12px;margin-bottom:8px">';
    html += '<i class="fas fa-user-circle" style="color:rgba(255,255,255,0.9);font-size:24px"></i>';
    html += '<div><div style="font-size:11px;color:rgba(255,255,255,0.8);font-weight:700;text-transform:uppercase;letter-spacing:1px">Total Pagado</div>';
    html += '<div style="font-size:13px;color:rgba(255,255,255,0.9);font-weight:600">CLIENTE</div></div></div>';
    html += '<div style="font-size:32px;font-weight:900;color:#fff;letter-spacing:-1px">$' + data.montos.total_final.toLocaleString('es-CL') + '</div>';
    html += '<div style="font-size:12px;color:rgba(255,255,255,0.7);margin-top:8px;font-weight:600"><i class="fas fa-credit-card"></i> ' + data.montos.metodo_pago_cliente + '</div></div>';
    
    // Comisión y Neto
    html += '<div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem">';
    html += '<div style="background:#fff;border:2px solid #fca5a5;border-radius:10px;padding:1.25rem;text-align:center">';
    html += '<div style="font-size:10px;color:#991b1b;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Comisión ABCPet</div>';
    html += '<div style="font-size:24px;font-weight:900;color:#dc2626;margin-bottom:4px">-$' + data.montos.comision_abcpet.toLocaleString('es-CL') + '</div>';
    html += '<div style="font-size:11px;color:#991b1b;font-weight:600">25% del subtotal</div></div>';
    
    html += '<div style="background:#fff;border:3px solid #10b981;border-radius:10px;padding:1.25rem;text-align:center;box-shadow:0 2px 6px rgba(16,185,129,0.2)">';
    html += '<div style="font-size:10px;color:#065f46;font-weight:700;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px">Recibe SuperAmigo</div>';
    html += '<div style="font-size:24px;font-weight:900;color:#10b981;margin-bottom:4px">$' + data.montos.monto_neto_superamigo.toLocaleString('es-CL') + '</div>';
    html += '<div style="font-size:11px;color:#065f46;font-weight:600">75% - Tarifa admin</div></div></div></div>';
    
    // Info de pago
    if (data.cotizacion.fecha_pago) {
        html += '<div style="background:' + bgEstado + ';padding:1.5rem;border-radius:12px;border:2px solid ' + colorEstado + '">';
        html += '<div style="font-size:13px;font-weight:800;color:' + textEstado + ';margin-bottom:1rem;display:flex;align-items:center;gap:10px">';
        html += '<i class="fas fa-check-circle" style="font-size:18px"></i><span style="text-transform:uppercase;letter-spacing:1px">Información de Pago</span></div>';
        html += '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:1.5rem">';
        html += '<div><div style="font-size:10px;color:' + textEstado + ';margin-bottom:6px;text-transform:uppercase;font-weight:600;opacity:0.8">Fecha de Pago</div>';
        html += '<div style="font-size:16px;font-weight:700;color:' + textEstado + '">' + data.cotizacion.fecha_pago + '</div></div>';
        if (data.cotizacion.notas_pago) {
            html += '<div><div style="font-size:10px;color:' + textEstado + ';margin-bottom:6px;text-transform:uppercase;font-weight:600;opacity:0.8">Notas</div>';
            html += '<div style="font-size:14px;font-weight:600;color:' + textEstado + '">' + data.cotizacion.notas_pago + '</div></div>';
        }
        html += '</div></div>';
    }
    
    // Mensaje
    if (data.mensaje_respuesta) {
        html += '<div style="background:#eff6ff;padding:1.5rem;border-radius:12px;border-left:4px solid #3b82f6">';
        html += '<div style="font-size:11px;color:#1e40af;margin-bottom:8px;text-transform:uppercase;font-weight:700;letter-spacing:1px"><i class="fas fa-comment-dots"></i> Mensaje</div>';
        html += '<div style="font-size:14px;color:#1e3a8a;line-height:1.6">' + data.mensaje_respuesta + '</div></div>';
    }
    
    html += '</div>';
    contentDiv.innerHTML = html;
};
