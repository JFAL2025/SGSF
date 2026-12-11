import json
import re
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from F37.application.services import (
    UsuarioService, 
    AuthService, 
    CargoService, 
    RolService, 
    ReporteRiesgoService,
    ClaseService,
    PeligroService,
    LeccionAprendidaService,
    SalidaNoConformeService,
    PlanCambioService,
    NoConformidadService,
    OportunidadMejoraService,
)


# ==========================================
# --- API JSON ---
# ==========================================
@csrf_exempt
def usuario_list_create(request):
    svc = UsuarioService()
    if request.method == "GET":
        return JsonResponse({"data": svc.listar()})
    if request.method == "POST":
        data = json.loads(request.body)
        return JsonResponse({"data": svc.crear(data)}, status=201)
    return JsonResponse({"error": "método no permitido"}, status=405)


@csrf_exempt
def usuario_detail(request, id: int):
    svc = UsuarioService()
    if request.method == "GET":
        item = svc.obtener(id)
        if not item:
            return JsonResponse({"error": "no encontrado"}, status=404)
        return JsonResponse({"data": item})
    if request.method == "PUT":
        data = json.loads(request.body)
        return JsonResponse({"data": svc.actualizar(id, data)})
    if request.method == "DELETE":
        svc.borrar(id)
        return JsonResponse({"ok": True})
    return JsonResponse({"error": "método no permitido"}, status=405)


@csrf_exempt
def api_peligros_por_clase(request, id_clase):
    if request.method == "GET":
        peligro_svc = PeligroService()
        todos_peligros = peligro_svc.listar()
        peligros_filtrados = [p for p in todos_peligros if str(p["id_clase"]) == str(id_clase)]
        return JsonResponse({"peligros": peligros_filtrados})
    return JsonResponse({"error": "Método no permitido"}, status=405)


# ==========================================
# --- HTML / SESIÓN ---
# ==========================================
def login_view(request):
    if request.session.get("id_usuario"):
        return redirect("usuario_panel")

    error = None
    if request.method == "POST":
        correo = request.POST.get("correo", "").strip()
        contrasena = request.POST.get("contrasena", "")
        user = AuthService().login(correo, contrasena)
        
        if user:
            request.session["id_usuario"] = user["id_usuario"]
            request.session["nombre"] = user["nombre"]
            request.session["id_rol"] = user["id_rol"]
            return redirect("usuario_panel")
            
        error = "Credenciales inválidas o usuario inactivo"

    return render(request, "usuario/login.html", {"error": error})


def logout_view(request):
    if request.method == "POST":
        request.session.flush()
        return redirect("login")
    return redirect("usuario_panel")


# ==========================================
# --- PANELES PROTEGIDOS ---
# ==========================================
@never_cache
def usuario_panel_html(request):
    if not request.session.get("id_usuario"):
        return redirect("login")
    
    contexto = {
        "usuario": request.session.get("nombre"),
    }

    id_rol = request.session.get("id_rol")
    mi_id = request.session.get("id_usuario")

    total_pendientes = 0

    if id_rol == 1:  # Administrador
        contexto["total_usuarios"] = len(UsuarioService().listar())
        contexto["total_clases"] = len(ClaseService().listar())
        contexto["total_peligros"] = len(PeligroService().listar())
        contexto["total_registros_sistema"] = (
            len(ReporteRiesgoService().listar_todos())
            + len(LeccionAprendidaService().listar_todos())
            + len(NoConformidadService().listar_todos())
            + len(SalidaNoConformeService().listar_todos())
            + len(PlanCambioService().listar_todos())
            + len(OportunidadMejoraService().listar_todos())
        )

    elif id_rol == 3:  # Coordinador
        # Reportes
        svc_riesgo = ReporteRiesgoService()
        todos_riesgos = svc_riesgo.listar_todos()
        mis_riesgos_pendientes = [r for r in todos_riesgos if r.get("id_coordinador_asignado") == mi_id and (r.get("estado") == "En Ejecución" or not r.get("estado"))]
        contexto["reportes_pendientes"] = mis_riesgos_pendientes
        contexto["reportes_completados"] = [r for r in todos_riesgos if r.get("id_coordinador_asignado") == mi_id and r.get("estado") == "Finalizado"]

        # Lecciones
        svc_lecciones = LeccionAprendidaService()
        todas_lecciones = svc_lecciones.listar_todos()
        mis_lecciones_pendientes = [l for l in todas_lecciones if l.get("id_coordinador_asignado") == mi_id and (l.get("estado") == "En Ejecución" or not l.get("estado"))]
        contexto["lecciones_pendientes"] = mis_lecciones_pendientes
        contexto["lecciones_completadas"] = [l for l in todas_lecciones if l.get("id_coordinador_asignado") == mi_id and l.get("estado") == "Finalizado"]

        # SNC
        svc_snc = SalidaNoConformeService()
        todas_snc = svc_snc.listar_todos()
        mis_snc_pendientes = [s for s in todas_snc if s.get("id_coordinador_asignado") == mi_id and (s.get("estado") == "En Ejecución" or not s.get("estado"))]
        contexto["snc_pendientes"] = mis_snc_pendientes
        contexto["snc_completadas"] = [s for s in todas_snc if s.get("id_coordinador_asignado") == mi_id and s.get("estado") == "Finalizado"]

        # Planes de Cambio
        svc_planes = PlanCambioService()
        todos_planes = svc_planes.listar_todos()
        mis_planes_pendientes = [p for p in todos_planes if p.get("id_coordinador_asignado") == mi_id and (p.get("estado") == "En Ejecución" or not p.get("estado"))]
        contexto["planes_pendientes"] = mis_planes_pendientes
        contexto["planes_completados"] = [p for p in todos_planes if p.get("id_coordinador_asignado") == mi_id and p.get("estado") == "Finalizado"]

        # No Conformidades
        svc_nc = NoConformidadService()
        todas_nc = svc_nc.listar_todos()
        mis_nc_pendientes = [n for n in todas_nc if n.get("id_coordinador_asignado") == mi_id and (n.get("estado") == "En Ejecución" or not n.get("estado"))]
        contexto["nc_pendientes"] = mis_nc_pendientes
        contexto["nc_completadas"] = [n for n in todas_nc if n.get("id_coordinador_asignado") == mi_id and n.get("estado") == "Finalizado"]

        # Oportunidades de Mejora
        svc_om = OportunidadMejoraService()
        todas_om = svc_om.listar_todos()
        mis_om_pendientes = [o for o in todas_om if o.get("id_coordinador_asignado") == mi_id and (o.get("estado") == "En Ejecución" or not o.get("estado"))]
        contexto["om_pendientes"] = mis_om_pendientes
        contexto["om_completadas"] = [o for o in todas_om if o.get("id_coordinador_asignado") == mi_id and o.get("estado") == "Finalizado"]

        total_pendientes = (
            len(mis_riesgos_pendientes) + len(mis_lecciones_pendientes) 
            + len(mis_snc_pendientes) + len(mis_planes_pendientes)
            + len(mis_nc_pendientes) + len(mis_om_pendientes)
        )

    elif id_rol == 2:  # Encargado
        mis_registros = []

        for r in ReporteRiesgoService().listar_todos():
            if str(r.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "Reporte de Riesgo",
                    "detalle": r.get("riesgos") or r.get("actividad") or "Sin descripción",
                    "estado": r.get("estado") or "En Ejecución",
                })

        for l in LeccionAprendidaService().listar_todos():
            if str(l.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "Lección Aprendida",
                    "detalle": l.get("descripcion_situacion") or l.get("impacto_situacion") or "Sin descripción",
                    "estado": l.get("estado") or "En Ejecución",
                })

        for nc in NoConformidadService().listar_todos():
            if str(nc.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "No Conformidad",
                    "detalle": nc.get("descripcion_nc") or nc.get("causa_raiz") or "Sin descripción",
                    "estado": nc.get("estado") or "En Ejecución",
                })

        for s in SalidaNoConformeService().listar_todos():
            if str(s.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "Salida No Conforme",
                    "detalle": s.get("descripcion_situacion_snc") or s.get("impacto_situacion_snc") or "Sin descripción",
                    "estado": s.get("estado") or "En Ejecución",
                })

        for p in PlanCambioService().listar_todos():
            if str(p.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "Plan de Cambio",
                    "detalle": p.get("nombre_proyecto") or p.get("objetivo") or "Sin proyecto",
                    "estado": p.get("estado") or "En Ejecución",
                })

        for o in OportunidadMejoraService().listar_todos():
            if str(o.get("id_usuario")) == str(mi_id):
                mis_registros.append({
                    "tipo": "Oportunidad de Mejora",
                    "detalle": o.get("descripcion_om") or o.get("beneficios_esperados_om") or "Sin descripción",
                    "estado": o.get("estado") or "En Ejecución",
                })

        contexto["mis_registros"] = mis_registros
        total_pendientes = sum(1 for item in mis_registros if item["estado"] != "Finalizado")

    contexto["total_pendientes"] = total_pendientes

    return render(request, "usuario/panel.html", contexto)


@never_cache
def reportes_view(request):
    if request.session.get("id_rol") not in [1, 2]:
        return redirect("usuario_panel")
    
    return render(request, "usuario/reportes.html", {
        "usuario": request.session.get("nombre")
    })


# ==========================================
# --- CRUD DE USUARIOS ---
# ==========================================
@never_cache
def admin_usuarios_view(request):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = UsuarioService()
    cargo_svc = CargoService()
    rol_svc = RolService()
    
    if request.method == "POST":
        data = {
            "nombre": request.POST.get("nombre"),
            "apellido": request.POST.get("apellido"),
            "correo": request.POST.get("correo"),
            "contrasena": request.POST.get("contrasena"),
            "id_cargo": request.POST.get("id_cargo"),
            "id_rol": request.POST.get("id_rol"),
            "estado": request.POST.get("estado") == "True"
        }
        svc.crear(data)
        return redirect("admin_usuarios")

    usuario_editar = None
    if request.GET.get("action") == "editar" and request.GET.get("id"):
        usuario_editar = svc.obtener(request.GET.get("id"))

    usuarios = svc.listar()
    cargos_opciones = cargo_svc.listar()
    roles_opciones = rol_svc.listar()
    
    return render(request, "usuario/admin_usuarios.html", {
        "usuario": request.session.get("nombre"),
        "usuarios": usuarios,
        "usuario_editar": usuario_editar,
        "cargos": cargos_opciones,
        "roles": roles_opciones
    })


@never_cache
def editar_usuario_view(request, id):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = UsuarioService()
        data = {
            "nombre": request.POST.get("nombre"),
            "apellido": request.POST.get("apellido"),
            "correo": request.POST.get("correo"),
            "id_cargo": request.POST.get("id_cargo"),
            "id_rol": request.POST.get("id_rol"),
            "estado": request.POST.get("estado") == "True"
        }
        
        if request.POST.get("contrasena"):
            data["contrasena"] = request.POST.get("contrasena")
            
        svc.actualizar(id, data)
        
    return redirect("admin_usuarios")


@never_cache
def eliminar_usuario_view(request, id):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = UsuarioService()
        svc.borrar(id)
        
    return redirect("admin_usuarios")


# ==========================================
# --- GESTIÓN DE CARGOS (ADMIN) ---
# ==========================================
@never_cache
def admin_cargos_view(request):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = CargoService()
    
    if request.method == "POST":
        data = {
            "nombre_cargo": request.POST.get("nombre_cargo"),
            "descripcion": request.POST.get("descripcion"),
        }
        svc.crear(data)
        messages.success(request, "¡Cargo creado exitosamente!")
        return redirect("admin_cargos")
    
    cargos = svc.listar()
    return render(request, "usuario/admin_cargos.html", {
        "usuario": request.session.get("nombre"),
        "cargos": cargos
    })


@never_cache
def editar_cargo_view(request, id_cargo):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = CargoService()
    
    if request.method == "POST":
        data = {
            "nombre_cargo": request.POST.get("nombre_cargo"),
            "descripcion": request.POST.get("descripcion"),
        }
        svc.actualizar(id_cargo, data)
        messages.success(request, "¡Cargo actualizado exitosamente!")
        return redirect("admin_cargos")
    
    cargo = svc.obtener(id_cargo)
    return render(request, "usuario/editar_cargo.html", {
        "usuario": request.session.get("nombre"),
        "cargo": cargo
    })


@never_cache
def eliminar_cargo_view(request, id_cargo):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = CargoService()
        svc.borrar(id_cargo)
        messages.success(request, "¡Cargo eliminado exitosamente!")
    return redirect("admin_cargos")


# ==========================================
# --- GESTIÓN DE ROLES (ADMIN) ---
# ==========================================
@never_cache
def admin_roles_view(request):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = RolService()
    
    if request.method == "POST":
        data = {
            "nombre_rol": request.POST.get("nombre_rol"),
            "estado": request.POST.get("estado") == "True",
        }
        svc.crear(data)
        messages.success(request, "¡Rol creado exitosamente!")
        return redirect("admin_roles")
    
    roles = svc.listar()
    return render(request, "usuario/admin_roles.html", {
        "usuario": request.session.get("nombre"),
        "roles": roles
    })


@never_cache
def editar_rol_view(request, id_rol):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = RolService()
    
    if request.method == "POST":
        data = {
            "nombre_rol": request.POST.get("nombre_rol"),
            "estado": request.POST.get("estado") == "True",
        }
        svc.actualizar(id_rol, data)
        messages.success(request, "¡Rol actualizado exitosamente!")
        return redirect("admin_roles")
    
    rol = svc.obtener(id_rol)
    return render(request, "usuario/editar_rol.html", {
        "usuario": request.session.get("nombre"),
        "rol": rol
    })


@never_cache
def eliminar_rol_view(request, id_rol):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = RolService()
        svc.borrar(id_rol)
        messages.success(request, "¡Rol eliminado exitosamente!")
    return redirect("admin_roles")


# ==========================================
# --- REPORTE RIESGO ---
# ==========================================
@never_cache
def nuevo_reporte_riesgo_view(request):
    if request.session.get("id_rol") not in [1, 2]:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = ReporteRiesgoService()
        
        def safe_int(val):
            try:
                return int(val) if val else None
            except ValueError:
                return None

        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_clase": request.POST.get("id_clase") or None,
            "id_peligro": request.POST.get("id_peligro") or None,
            "origen_mejora_riesgo": request.POST.get("origen_mejora_riesgo"),
            "riesgos": request.POST.get("riesgos"),
            "actividad": request.POST.get("actividad"),
            "areas_trabajo": request.POST.get("areas_trabajo"),
            "lugar": request.POST.get("lugar"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            
            "exposicion_inicial": safe_int(request.POST.get("exposicion_inicial")),
            "posibilidad_inicial": safe_int(request.POST.get("posibilidad_inicial")),
            "probabilidad_inicial": safe_int(request.POST.get("probabilidad_inicial")),
            "severidad_inicial": safe_int(request.POST.get("severidad_inicial")),
            "nivel_riesgo_inicial": request.POST.get("nivel_riesgo_inicial"),
            
            "requisitos_legales": request.POST.get("requisitos_legales"),
            "eliminacion_sustitucion": request.POST.get("eliminacion_sustitucion"),
            "infraestructura": request.POST.get("infraestructura"),
            "inspeccion": request.POST.get("inspeccion"),
            "senalizacion": request.POST.get("senalizacion"),
            "procedimientos": request.POST.get("procedimientos"),
            "formacion": request.POST.get("formacion"),
            "epp": request.POST.get("epp"),
            "otros": request.POST.get("otros"),
            
            "exposicion_residual": safe_int(request.POST.get("exposicion_residual")),
            "posibilidad_residual": safe_int(request.POST.get("posibilidad_residual")),
            "probabilidad_residual": safe_int(request.POST.get("probabilidad_residual")),
            "severidad_residual": safe_int(request.POST.get("severidad_residual")),
            "nivel_riesgo_residual": request.POST.get("nivel_riesgo_residual"),
            "estado": "En Ejecución",
        }
        
        svc.crear(data)
        messages.success(request, "¡Reporte de Riesgo registrado y asignado exitosamente!")
        return redirect("usuario_panel")

    clase_svc = ClaseService()
    clases = clase_svc.listar()
    
    id_clase_seleccionada = request.GET.get("id_clase")
    if id_clase_seleccionada:
        peligro_svc = PeligroService()
        todos_peligros = peligro_svc.listar()
        peligros = [p for p in todos_peligros if str(p["id_clase"]) == str(id_clase_seleccionada)]
    else:
        peligros = []

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/reporte_riesgo.html", {
        "usuario": request.session.get("nombre"),
        "clases": clases,
        "peligros": peligros,
        "coordinadores": coordinadores,
        "id_clase_seleccionada": int(id_clase_seleccionada) if id_clase_seleccionada else None
    })


@never_cache
def completar_reporte_coordinador_view(request, id_reporte):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = ReporteRiesgoService()
    reporte = svc.obtener(id_reporte)

    if not reporte or reporte.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar este reporte o no está asignado a ti.")
        return redirect("usuario_panel")
    
    if request.method == "POST":
        def safe_int(val):
            try:
                return int(val) if val else None
            except ValueError:
                return None

        data = {
            "requisitos_legales": request.POST.get("requisitos_legales"),
            "eliminacion_sustitucion": request.POST.get("eliminacion_sustitucion"),
            "infraestructura": request.POST.get("infraestructura"),
            "inspeccion": request.POST.get("inspeccion"),
            "senalizacion": request.POST.get("senalizacion"),
            "procedimientos": request.POST.get("procedimientos"),
            "formacion": request.POST.get("formacion"),
            "epp": request.POST.get("epp"),
            "otros": request.POST.get("otros"),
            "exposicion_residual": safe_int(request.POST.get("exposicion_residual")),
            "posibilidad_residual": safe_int(request.POST.get("posibilidad_residual")),
            "probabilidad_residual": safe_int(request.POST.get("probabilidad_residual")),
            "severidad_residual": safe_int(request.POST.get("severidad_residual")),
            "nivel_riesgo_residual": request.POST.get("nivel_riesgo_residual"),
            "estado": "Finalizado",
        }
        svc.actualizar(id_reporte, data)
        messages.success(request, "¡Reporte completado y finalizado exitosamente!")
        return redirect("usuario_panel")
    
    return render(request, "usuario/completar_reporte.html", {
        "usuario": request.session.get("nombre"),
        "reporte": reporte
    })


# ==========================================
# --- LECCIÓN APRENDIDA ---
# ==========================================
@never_cache
def nueva_leccion_aprendida_view(request):
    if request.session.get("id_rol") != 2:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = LeccionAprendidaService()
        
        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            "descripcion_situacion": request.POST.get("descripcion_situacion"),
            "impacto_situacion": request.POST.get("impacto_situacion"),
            "recomendacion": request.POST.get("recomendacion"),
            "estado": "En Ejecución",
        }
        svc.crear(data)
        messages.success(request, "¡Lección aprendida registrada y asignada exitosamente!")
        return redirect("usuario_panel")

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/leccion_aprendida.html", {
        "usuario": request.session.get("nombre"),
        "coordinadores": coordinadores
    })


@never_cache
def completar_leccion_coordinador_view(request, id_leccion):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = LeccionAprendidaService()
    leccion = svc.obtener(id_leccion)

    if not leccion or leccion.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar esta lección o no está asignada a ti.")
        return redirect("usuario_panel")

    if request.method == "POST":
        data = {
            "accion_a_tomar": request.POST.get("accion_a_tomar"),
            "responsable_aplicar": request.POST.get("responsable_aplicar"),
            "fecha_aplicacion": request.POST.get("fecha_aplicacion") or None,
            "criterio_eficacia": request.POST.get("criterio_eficacia"),
            "justificacion": request.POST.get("justificacion"),
            "estado": "Finalizado",
        }
        svc.actualizar(id_leccion, data)
        messages.success(request, "¡Lección aprendida completada y finalizada exitosamente!")
        return redirect("usuario_panel")

    return render(request, "usuario/completar_leccion.html", {
        "usuario": request.session.get("nombre"),
        "leccion": leccion
    })


# ==========================================
# --- SALIDA NO CONFORME ---
# ==========================================
@never_cache
def nueva_salida_no_conforme_view(request):
    if request.session.get("id_rol") != 2:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = SalidaNoConformeService()
        
        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            "origen_mejora_snc": request.POST.get("origen_mejora_snc"),
            "mejora_snc": request.POST.get("mejora_snc"),
            "descripcion_situacion_snc": request.POST.get("descripcion_situacion_snc"),
            "impacto_situacion_snc": request.POST.get("impacto_situacion_snc"),
            "recomendacion_snc": request.POST.get("recomendacion_snc"),
            "estado": "En Ejecución",
        }
        svc.crear(data)
        messages.success(request, "¡Salida No Conforme registrada y asignada exitosamente!")
        return redirect("usuario_panel")

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/salida_no_conforme.html", {
        "usuario": request.session.get("nombre"),
        "coordinadores": coordinadores
    })


@never_cache
def completar_salida_no_conforme_view(request, id_snc):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = SalidaNoConformeService()
    snc = svc.obtener(id_snc)

    if not snc or snc.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar esta SNC o no está asignada a ti.")
        return redirect("usuario_panel")

    if request.method == "POST":
        data = {
            "accion_a_tomar_snc": request.POST.get("accion_a_tomar_snc"),
            "responsable_verificacion": request.POST.get("responsable_verificacion"),
            "fecha_verificacion": request.POST.get("fecha_verificacion") or None,
            "fecha_aplicacion": request.POST.get("fecha_aplicacion") or None,
            "justificacion_snc": request.POST.get("justificacion_snc"),
            "resultado_verificacion_eficacia": request.POST.get("resultado_verificacion_eficacia"),
            "estado": "Finalizado",
        }
        svc.actualizar(id_snc, data)
        messages.success(request, "¡Salida No Conforme completada y finalizada exitosamente!")
        return redirect("usuario_panel")

    return render(request, "usuario/completar_salida_no_conforme.html", {
        "usuario": request.session.get("nombre"),
        "snc": snc
    })


# ==========================================
# --- PLAN DE CAMBIOS ---
# ==========================================
@never_cache
def nuevo_plan_cambio_view(request):
    if request.session.get("id_rol") != 2:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = PlanCambioService()
        
        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            "nombre_proyecto": request.POST.get("nombre_proyecto"),
            "objetivo": request.POST.get("objetivo"),
            "descripcion_cambio": request.POST.get("descripcion_cambio"),
            "beneficios_esperados": request.POST.get("beneficios_esperados"),
            "fecha_inicio": request.POST.get("fecha_inicio") or None,
            "cronograma": request.POST.get("cronograma"),
            "presupuesto": request.POST.get("presupuesto") or None,
            "estado_aprobacion": request.POST.get("estado_aprobacion"),
            "respaldo_aprobacion": request.POST.get("respaldo_aprobacion"),
            "respaldo_cambio": request.POST.get("respaldo_cambio"),
            "estado": "En Ejecución",
        }
        svc.crear(data)
        messages.success(request, "¡Plan de Cambios registrado y asignado exitosamente!")
        return redirect("usuario_panel")

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/plan_cambio.html", {
        "usuario": request.session.get("nombre"),
        "coordinadores": coordinadores
    })


@never_cache
def completar_plan_cambio_view(request, id_plan_cambio):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = PlanCambioService()
    plan = svc.obtener(id_plan_cambio)

    if not plan or plan.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar este Plan de Cambios o no está asignado a ti.")
        return redirect("usuario_panel")

    if request.method == "POST":
        data = {
            "justificacion_resultado_eficacia": request.POST.get("justificacion_resultado_eficacia"),
            "resultado_verificacion_eficacia": request.POST.get("resultado_verificacion_eficacia"),
            "fecha_revision_eficacia": request.POST.get("fecha_revision_eficacia") or None,
            "estado": "Finalizado",
        }
        svc.actualizar(id_plan_cambio, data)
        messages.success(request, "¡Plan de Cambios completado y finalizado exitosamente!")
        return redirect("usuario_panel")

    return render(request, "usuario/completar_plan_cambio.html", {
        "usuario": request.session.get("nombre"),
        "plan": plan
    })


# ==========================================
# --- NO CONFORMIDAD ---
# ==========================================
@never_cache
def nueva_no_conformidad_view(request):
    if request.session.get("id_rol") != 2:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = NoConformidadService()
        
        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            "descripcion_nc": request.POST.get("descripcion_nc"),
            "causa_raiz": request.POST.get("causa_raiz"),
            "accion_a_tomar_nc": request.POST.get("accion_a_tomar_nc"),
            "acciones_correctivas": request.POST.get("acciones_correctivas"),
            "responsable_verificacion_nc": request.POST.get("responsable_verificacion_nc"),
            "metodo_verificacion_eficacia": request.POST.get("metodo_verificacion_eficacia"),
            "criterio_eficacia_nc": request.POST.get("criterio_eficacia_nc"),
            "fecha_limite_verificacion": request.POST.get("fecha_limite_verificacion") or None,
            "estado": "En Ejecución",
        }
        svc.crear(data)
        messages.success(request, "¡No Conformidad registrada y asignada exitosamente!")
        return redirect("usuario_panel")

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/no_conformidad.html", {
        "usuario": request.session.get("nombre"),
        "coordinadores": coordinadores
    })


@never_cache
def completar_no_conformidad_view(request, id_nc):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = NoConformidadService()
    nc = svc.obtener(id_nc)

    if not nc or nc.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar esta No Conformidad o no está asignada a ti.")
        return redirect("usuario_panel")

    if request.method == "POST":
        data = {
            "revisor_eficacia_designado": request.POST.get("revisor_eficacia_designado"),
            "fecha_revision_eficacia": request.POST.get("fecha_revision_eficacia") or None,
            "resultado_verificacion_eficacia": request.POST.get("resultado_verificacion_eficacia"),
            "justificacion_resultado_eficacia": request.POST.get("justificacion_resultado_eficacia"),
            "estado": "Finalizado",
        }
        svc.actualizar(id_nc, data)
        messages.success(request, "¡No Conformidad completada y finalizada exitosamente!")
        return redirect("usuario_panel")

    return render(request, "usuario/completar_no_conformidad.html", {
        "usuario": request.session.get("nombre"),
        "nc": nc
    })


# ==========================================
# --- OPORTUNIDAD DE MEJORA ---
# ==========================================
@never_cache
def nueva_oportunidad_mejora_view(request):
    if request.session.get("id_rol") != 2:
        return redirect("usuario_panel")

    if request.method == "POST":
        svc = OportunidadMejoraService()
        
        data = {
            "id_usuario": request.session.get("id_usuario"),
            "id_coordinador_asignado": request.POST.get("id_coordinador_asignado") or None,
            "descripcion_om": request.POST.get("descripcion_om"),
            "beneficios_esperados_om": request.POST.get("beneficios_esperados_om"),
            "viabilidad_tecnica_economica": request.POST.get("viabilidad_tecnica_economica"),
            "restricciones_normativas_legales": request.POST.get("restricciones_normativas_legales"),
            "deseabilidad_para_fo": request.POST.get("deseabilidad_para_fo"),
            "estado": "En Ejecución",
        }
        svc.crear(data)
        messages.success(request, "¡Oportunidad de Mejora registrada y asignada exitosamente!")
        return redirect("usuario_panel")

    usuario_svc = UsuarioService()
    todos_usuarios = usuario_svc.listar()
    coordinadores = [u for u in todos_usuarios if u.get("id_rol") == 3 and u.get("estado") == True]

    return render(request, "usuario/oportunidad_mejora.html", {
        "usuario": request.session.get("nombre"),
        "coordinadores": coordinadores
    })


@never_cache
def completar_oportunidad_mejora_view(request, id_om):
    if request.session.get("id_rol") != 3:
        return redirect("usuario_panel")

    svc = OportunidadMejoraService()
    om = svc.obtener(id_om)

    if not om or om.get("id_coordinador_asignado") != request.session.get("id_usuario"):
        messages.error(request, "No tienes permiso para completar esta Oportunidad de Mejora o no está asignada a ti.")
        return redirect("usuario_panel")

    if request.method == "POST":
        data = {
            "acciones_a_tomar_om": request.POST.get("acciones_a_tomar_om"),
            "fecha_aplicacion_om": request.POST.get("fecha_aplicacion_om") or None,
            "metodo_verificacion_eficacia_om": request.POST.get("metodo_verificacion_eficacia_om"),
            "criterio_eficacia_om": request.POST.get("criterio_eficacia_om"),
            "verificador_eficacia_designado": request.POST.get("verificador_eficacia_designado"),
            "fecha_verificacion_eficacia_om": request.POST.get("fecha_verificacion_eficacia_om") or None,
            "resultado_verificacion_eficacia_om": request.POST.get("resultado_verificacion_eficacia_om"),
            "justificacion_resultado_eficacia_om": request.POST.get("justificacion_resultado_eficacia_om"),
            "estado": "Finalizado",
        }
        svc.actualizar(id_om, data)
        messages.success(request, "¡Oportunidad de Mejora completada y finalizada exitosamente!")
        return redirect("usuario_panel")

    return render(request, "usuario/completar_oportunidad_mejora.html", {
        "usuario": request.session.get("nombre"),
        "om": om
    })


# ==========================================
# --- NOTIFICACIONES ---
# ==========================================
@never_cache
def notificaciones_view(request):
    if not request.session.get("id_usuario"):
        return redirect("login")
    
    id_rol = request.session.get("id_rol")
    mi_id = request.session.get("id_usuario")
    
    contexto = {
        "usuario": request.session.get("nombre"),
        "reportes_pendientes": [],
        "lecciones_pendientes": [],
        "snc_pendientes": [],
        "planes_pendientes": [],
        "nc_pendientes": [],
        "om_pendientes": [],
    }
    
    if id_rol == 3:  # Coordinador
        svc_riesgo = ReporteRiesgoService()
        todos_riesgos = svc_riesgo.listar_todos()
        contexto["reportes_pendientes"] = [r for r in todos_riesgos if r.get("id_coordinador_asignado") == mi_id and (r.get("estado") == "En Ejecución" or not r.get("estado"))]
        
        svc_lecciones = LeccionAprendidaService()
        todas_lecciones = svc_lecciones.listar_todos()
        contexto["lecciones_pendientes"] = [l for l in todas_lecciones if l.get("id_coordinador_asignado") == mi_id and (l.get("estado") == "En Ejecución" or not l.get("estado"))]

        svc_snc = SalidaNoConformeService()
        todas_snc = svc_snc.listar_todos()
        contexto["snc_pendientes"] = [s for s in todas_snc if s.get("id_coordinador_asignado") == mi_id and (s.get("estado") == "En Ejecución" or not s.get("estado"))]

        svc_planes = PlanCambioService()
        todos_planes = svc_planes.listar_todos()
        contexto["planes_pendientes"] = [p for p in todos_planes if p.get("id_coordinador_asignado") == mi_id and (p.get("estado") == "En Ejecución" or not p.get("estado"))]

        svc_nc = NoConformidadService()
        todas_nc = svc_nc.listar_todos()
        contexto["nc_pendientes"] = [n for n in todas_nc if n.get("id_coordinador_asignado") == mi_id and (n.get("estado") == "En Ejecución" or not n.get("estado"))]

        svc_om = OportunidadMejoraService()
        todas_om = svc_om.listar_todos()
        contexto["om_pendientes"] = [o for o in todas_om if o.get("id_coordinador_asignado") == mi_id and (o.get("estado") == "En Ejecución" or not o.get("estado"))]
    
    elif id_rol == 2:  # Encargado
        svc_riesgo = ReporteRiesgoService()
        todos_riesgos = svc_riesgo.listar_todos()
        contexto["reportes_pendientes"] = [r for r in todos_riesgos if r.get("id_usuario") == mi_id and (r.get("estado") == "En Ejecución" or not r.get("estado"))]
    
    return render(request, "usuario/notificaciones.html", contexto)


# ==========================================
# --- GESTIÓN DE CLASES (ADMIN) ---
# ==========================================
@never_cache
def admin_clases_view(request):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = ClaseService()
    
    if request.method == "POST":
        data = {
            "nombre_clase": request.POST.get("nombre_clase"),
        }
        svc.crear(data)
        messages.success(request, "¡Clase creada exitosamente!")
        return redirect("admin_clases")
    
    clases = svc.listar()
    return render(request, "usuario/admin_clases.html", {
        "usuario": request.session.get("nombre"),
        "clases": clases
    })


@never_cache
def editar_clase_view(request, id_clase):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    svc = ClaseService()
    
    if request.method == "POST":
        data = {
            "nombre_clase": request.POST.get("nombre_clase"),
        }
        svc.actualizar(id_clase, data)
        messages.success(request, "¡Clase actualizada exitosamente!")
        return redirect("admin_clases")
    
    clase = svc.obtener(id_clase)
    return render(request, "usuario/editar_clase.html", {
        "usuario": request.session.get("nombre"),
        "clase": clase
    })


@never_cache
def eliminar_clase_view(request, id_clase):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = ClaseService()
        svc.borrar(id_clase)
        messages.success(request, "¡Clase eliminada exitosamente!")
    return redirect("admin_clases")


# ==========================================
# --- GESTIÓN DE PELIGROS (ADMIN) ---
# ==========================================
@never_cache
def admin_peligros_view(request):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    peligro_svc = PeligroService()
    clase_svc = ClaseService()
    
    if request.method == "POST":
        data = {
            "nombre_peligro": request.POST.get("nombre_peligro"),
            "id_clase": request.POST.get("id_clase"),
        }
        peligro_svc.crear(data)
        messages.success(request, "¡Peligro creado exitosamente!")
        return redirect("admin_peligros")
    
    peligros = peligro_svc.listar()
    clases = clase_svc.listar()
    return render(request, "usuario/admin_peligros.html", {
        "usuario": request.session.get("nombre"),
        "peligros": peligros,
        "clases": clases
    })


@never_cache
def editar_peligro_view(request, id_peligro):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    peligro_svc = PeligroService()
    clase_svc = ClaseService()
    
    if request.method == "POST":
        data = {
            "nombre_peligro": request.POST.get("nombre_peligro"),
            "id_clase": request.POST.get("id_clase"),
        }
        peligro_svc.actualizar(id_peligro, data)
        messages.success(request, "¡Peligro actualizado exitosamente!")
        return redirect("admin_peligros")
    
    peligro = peligro_svc.obtener(id_peligro)
    clases = clase_svc.listar()
    return render(request, "usuario/editar_peligro.html", {
        "usuario": request.session.get("nombre"),
        "peligro": peligro,
        "clases": clases
    })


@never_cache
def eliminar_peligro_view(request, id_peligro):
    if request.session.get("id_rol") != 1:
        return redirect("usuario_panel")
    
    if request.method == "POST":
        svc = PeligroService()
        svc.borrar(id_peligro)
        messages.success(request, "¡Peligro eliminado exitosamente!")
    return redirect("admin_peligros")


# ==========================================
# --- AGENTE SGSF ---
# ==========================================
def _obtener_registros_usuario(request):
    id_rol = request.session.get("id_rol")
    mi_id = request.session.get("id_usuario")
    registros = []

    def es_completado(item):
        return item.get("estado") == "Finalizado"

    def pertenece_al_usuario(item):
        if id_rol == 1:
            return True
        if id_rol == 3:
            return item.get("id_coordinador_asignado") == mi_id or item.get("id_usuario") == mi_id
        return str(item.get("id_usuario")) == str(mi_id)

    for r in ReporteRiesgoService().listar_todos():
        if pertenece_al_usuario(r):
            completado = es_completado(r)
            registros.append({
                "id": r.get("id_reporte_riesgo"),
                "tipo": "Reporte de Riesgo",
                "detalle": r.get("riesgos") or r.get("actividad") or "Sin descripción",
                "origen": r.get("origen_mejora_riesgo") or "",
                "impacto": r.get("riesgos") or "",
                "actividad": r.get("actividad") or "",
                "lugar": r.get("lugar") or r.get("areas_trabajo") or "",
                "causa_raiz": "",
                "completado": completado,
                "estado_texto": r.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/reporte/{r.get('id_reporte_riesgo')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    for l in LeccionAprendidaService().listar_todos():
        if pertenece_al_usuario(l):
            completado = es_completado(l)
            registros.append({
                "id": l.get("id_leccion"),
                "tipo": "Lección Aprendida",
                "detalle": l.get("descripcion_situacion") or l.get("impacto_situacion") or "Sin descripción",
                "origen": l.get("origen_mejora") or l.get("origen_mejora_leccion") or "",
                "impacto": l.get("impacto_situacion") or "",
                "actividad": "",
                "lugar": "",
                "causa_raiz": l.get("justificacion") or "",
                "completado": completado,
                "estado_texto": l.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/leccion-aprendida/{l.get('id_leccion')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    for nc in NoConformidadService().listar_todos():
        if pertenece_al_usuario(nc):
            completado = es_completado(nc)
            registros.append({
                "id": nc.get("id_nc"),
                "tipo": "No Conformidad",
                "detalle": nc.get("descripcion_nc") or nc.get("causa_raiz") or "Sin descripción",
                "origen": nc.get("origen_mejora_nc") or "",
                "impacto": nc.get("descripcion_nc") or "",
                "actividad": "",
                "lugar": "",
                "causa_raiz": nc.get("causa_raiz") or "",
                "completado": completado,
                "estado_texto": nc.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/no-conformidad/{nc.get('id_nc')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    for s in SalidaNoConformeService().listar_todos():
        if pertenece_al_usuario(s):
            completado = es_completado(s)
            registros.append({
                "id": s.get("id_snc"),
                "tipo": "Salida No Conforme",
                "detalle": s.get("descripcion_situacion_snc") or s.get("impacto_situacion_snc") or "Sin descripción",
                "origen": s.get("origen_mejora_snc") or "",
                "impacto": s.get("impacto_situacion_snc") or "",
                "actividad": "",
                "lugar": "",
                "causa_raiz": s.get("justificacion_snc") or "",
                "completado": completado,
                "estado_texto": s.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/salida-no-conforme/{s.get('id_snc')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    for p in PlanCambioService().listar_todos():
        if pertenece_al_usuario(p):
            completado = es_completado(p)
            registros.append({
                "id": p.get("id_plan_cambio"),
                "tipo": "Plan de Cambio",
                "detalle": p.get("nombre_proyecto") or p.get("objetivo") or "Sin proyecto",
                "origen": "",
                "impacto": p.get("descripcion_cambio") or "",
                "actividad": p.get("nombre_proyecto") or "",
                "lugar": "",
                "causa_raiz": "",
                "completado": completado,
                "estado_texto": p.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/plan-cambio/{p.get('id_plan_cambio')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    for o in OportunidadMejoraService().listar_todos():
        if pertenece_al_usuario(o):
            completado = es_completado(o)
            registros.append({
                "id": o.get("id_om"),
                "tipo": "Oportunidad de Mejora",
                "detalle": o.get("descripcion_om") or o.get("beneficios_esperados_om") or "Sin descripción",
                "origen": "",
                "impacto": o.get("beneficios_esperados_om") or "",
                "actividad": "",
                "lugar": "",
                "causa_raiz": "",
                "completado": completado,
                "estado_texto": o.get("estado") or "En Ejecución",
                "estado_filtro": "completado" if completado else "pendiente",
                "url_accion": f"/api/oportunidad-mejora/{o.get('id_om')}/completar/" if id_rol == 3 and not completado else "",
                "texto_accion": "Rellenar",
            })

    return registros


@never_cache
def dashboard_view(request):
    if not request.session.get("id_usuario"):
        return redirect("login")

    registros = _obtener_registros_usuario(request)
    total_completados = sum(1 for item in registros if item["completado"])
    total_pendientes = sum(1 for item in registros if not item["completado"])
    request.session["dashboard_cache_registros"] = registros

    contexto = {
        "usuario": request.session.get("nombre"),
        "registros": registros,
        "total_registros": len(registros),
        "total_completados": total_completados,
        "total_pendientes": total_pendientes,
    }
    return render(request, "usuario/dashboard.html", contexto)


def _construir_resumen_registros(registros):
    total = len(registros)
    completados = sum(1 for r in registros if r.get("completado"))
    pendientes = total - completados

    por_tipo = {}
    sin_detalle = 0
    for r in registros:
        tipo = r.get("tipo") or "Sin tipo"
        por_tipo[tipo] = por_tipo.get(tipo, 0) + 1
        detalle = (r.get("detalle") or "").strip()
        if not detalle or detalle == "Sin descripción" or len(detalle) <= 2:
            sin_detalle += 1

    tipo_mayor = max(por_tipo.items(), key=lambda x: x[1]) if por_tipo else ("Ninguno", 0)
    return {
        "total": total,
        "completados": completados,
        "pendientes": pendientes,
        "por_tipo": por_tipo,
        "tipo_mayor": tipo_mayor,
        "sin_detalle": sin_detalle,
    }


def _es_texto_prueba_o_ruido(texto):
    limpio = (texto or "").strip().lower()
    if not limpio or limpio in {"sin descripción", "sin detalle", "sin proyecto"} or len(limpio) <= 2:
        return True
    if any(pat in limpio for pat in ["qwd", "asdf", "eqth", "ktky", "dfvas", "iouiou", "efqef", "wdq"]):
        return True
    if len(limpio) >= 8 and " " not in limpio and not re.search(r"[aeiouáéíóú]", limpio):
        return True
    return False


def _clasificar_causa_texto(texto):
    t = (texto or "").lower()
    categorias = []
    if any(w in t for w in ["procedimiento", "norma", "instrucción", "instruccion", "omisión", "omision", "distracción", "distraccion", "descuido", "apuro", "prisa", "acto"]):
        categorias.append("Factor humano / procedimiento")
    if any(w in t for w in ["equipo", "máquina", "maquina", "herramienta", "freno", "piso", "resbaladizo", "iluminación", "iluminacion", "señalización", "senalizacion", "epp", "guarda", "vía", "via", "riel", "descarrilador", "infraestructura"]):
        categorias.append("Condición física / equipo / entorno")
    if any(w in t for w in ["capacitación", "capacitacion", "entrenamiento", "supervisión", "supervision", "mantenimiento", "planificación", "planificacion", "control", "auditoría", "auditoria"]):
        categorias.append("Gestión / supervisión / mantenimiento")
    return categorias


def _analizar_causas_accidentes(registros):
    if not registros:
        return (
            "No hay registros cargados para determinar por qué ocurren los accidentes. "
            "Para obtener una causa real, registra eventos indicando en 'Origen de la mejora' si es Accidente "
            "y en 'Impacto de la situación' (o causa raíz) qué ocurrió, dónde y qué condición o acción lo provocó."
        )

    accidentes_explicitos = []
    registros_con_causa_real = []
    registros_con_ruido = []
    categorias_detectadas = {}

    for r in registros:
        origen = (r.get("origen") or "").strip()
        impacto = (r.get("impacto") or "").strip()
        detalle = (r.get("detalle") or "").strip()
        causa = (r.get("causa_raiz") or "").strip()
        lugar = (r.get("lugar") or "").strip()
        actividad = (r.get("actividad") or "").strip()

        texto_base = impacto or causa or detalle
        es_accidente = "accidente" in origen.lower() or "accidente" in texto_base.lower()

        if _es_texto_prueba_o_ruido(origen) or _es_texto_prueba_o_ruido(texto_base):
            registros_con_ruido.append(f"#{r.get('id')} ({r.get('tipo')})")
        else:
            cats = _clasificar_causa_texto(f"{origen} {texto_base} {actividad} {lugar}")
            for c in cats:
                categorias_detectadas[c] = categorias_detectadas.get(c, 0) + 1
            registros_con_causa_real.append((r, origen, texto_base, cats))

        if es_accidente:
            accidentes_explicitos.append((r, origen, texto_base, lugar, actividad))

    if accidentes_explicitos or registros_con_causa_real:
        partes = []
        if accidentes_explicitos:
            partes.append(f"Se encontraron {len(accidentes_explicitos)} registro(s) vinculados a Accidente:")
            for reg, orig, desc, lug, act in accidentes_explicitos[:5]:
                ctx = " | ".join(x for x in [orig, lug, act] if x)
                partes.append(f"• #{reg.get('id')} ({reg.get('tipo')}): {desc or 'Sin impacto descrito'}" + (f" [{ctx}]" if ctx else ""))

        if categorias_detectadas:
            resumen_cats = ", ".join(f"{k}: {v}" for k, v in categorias_detectadas.items())
            partes.append(f"Determinación causal por patrones en los textos: {resumen_cats}.")
        elif registros_con_causa_real:
            partes.append("Hay descripciones textuales, pero no mencionan explícitamente si el origen fue por procedimiento, equipo/entorno o supervisión/mantenimiento.")

        if registros_con_ruido:
            partes.append(
                f"Limitación del diagnóstico: {len(registros_con_ruido)} registro(s) tienen texto de prueba o incompleto "
                f"({', '.join(registros_con_ruido[:5])}), lo que impide usarlos para determinar causas reales."
            )
        return "\n".join(partes)

    return (
        f"Determinación crítica: con los {len(registros)} registros actuales NO es posible establecer por qué ocurren los accidentes "
        f"porque ninguno está marcado como 'Accidente' en el origen de la mejora y los campos de origen/impacto contienen "
        f"texto de prueba o sin contexto causal ({len(registros_con_ruido)} registro(s) afectados: {', '.join(registros_con_ruido[:6])}).\n"
        f"Qué debes cargar para que el agente determine el 'por qué':\n"
        f"• En 'Origen de la mejora': indica 'Accidente' cuando corresponda.\n"
        f"• En 'Impacto de la situación' / 'Causa raíz': describe qué falló (ej. falta de señalización, omisión de procedimiento, falla de equipo, capacitación o supervisión) y el impacto concreto."
    )


@require_POST
@csrf_protect
def agente_sgsf_view(request):
    if not request.session.get("id_usuario"):
        return JsonResponse({"error": "No autenticado"}, status=401)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        payload = {}

    pregunta = (payload.get("mensaje") or "").strip().lower()
    registros = _obtener_registros_usuario(request)
    stats = _construir_resumen_registros(registros)

    modulos_clave = {
        "salida no conforme": "Salida No Conforme",
        "salidas no conforme": "Salida No Conforme",
        "snc": "Salida No Conforme",
        "riesgo": "Reporte de Riesgo",
        "lección": "Lección Aprendida",
        "leccion": "Lección Aprendida",
        "no conformidad": "No Conformidad",
        "plan de cambio": "Plan de Cambio",
        "oportunidad": "Oportunidad de Mejora",
    }

    if not pregunta or "resumen" in pregunta or "diagnóstico" in pregunta or "diagnostico" in pregunta or "estado" in pregunta:
        detalle_tipos = ", ".join(f"{k}: {v}" for k, v in stats["por_tipo"].items()) or "sin registros"
        respuesta = (
            f"Tienes {stats['total']} registros en total: {stats['completados']} finalizados "
            f"y {stats['pendientes']} en ejecución. "
            f"Por módulo: {detalle_tipos}."
        )
        if stats["sin_detalle"] > 0:
            respuesta += f" Observación: hay {stats['sin_detalle']} registro(s) sin descripción o con texto muy corto."

    elif any(
        k in pregunta
        for k in [
            "accidente",
            "accidentes",
            "ocurren",
            "ocurre",
            "causa",
            "causas",
            "por qué",
            "por que",
            "crítico",
            "critico",
            "análisis",
            "analisis",
            "falla",
            "fallas",
        ]
    ):
        respuesta = _analizar_causas_accidentes(registros)

    elif any(k in pregunta for k in modulos_clave):
        tipo_buscado = next((v for k, v in modulos_clave.items() if k in pregunta), None)
        items_mod = [r for r in registros if r.get("tipo") == tipo_buscado]
        comp_mod = sum(1 for r in items_mod if r.get("completado"))
        pend_mod = len(items_mod) - comp_mod
        respuesta = (
            f"En '{tipo_buscado}' hay {len(items_mod)} registro(s): "
            f"{comp_mod} finalizado(s) y {pend_mod} en ejecución/pendiente(s)."
        )

    elif "pendiente" in pregunta or "ejecución" in pregunta or "ejecucion" in pregunta:
        respuesta = (
            f"Hay {stats['pendientes']} registro(s) en ejecución/pendientes de {stats['total']} en total."
        )

    elif "completado" in pregunta or "finalizado" in pregunta:
        respuesta = (
            f"Hay {stats['completados']} registro(s) finalizados de {stats['total']} en total."
        )

    elif "carga" in pregunta or "más" in pregunta or "mas" in pregunta or "módulo" in pregunta or "modulo" in pregunta:
        modulo, cant = stats["tipo_mayor"]
        respuesta = f"El módulo con más registros es '{modulo}' con {cant}."

    elif "cuadro" in pregunta or "estadística" in pregunta or "estadistica" in pregunta or "porcentaje" in pregunta or "avance" in pregunta:
        pct = round((stats["completados"] / stats["total"]) * 100) if stats["total"] > 0 else 0
        lineas = [f"{m}: {c} reg." for m, c in stats["por_tipo"].items()]
        detalle_m = " | ".join(lineas) if lineas else "Sin registros"
        respuesta = (
            f"Cuadro Estadístico ({pct}% finalizados): Total={stats['total']}, "
            f"Finalizados={stats['completados']}, En Ejecución={stats['pendientes']}. "
            f"Detalle: {detalle_m}."
        )

    else:
        respuesta = (
            f"Estado actual: {stats['total']} registros ({stats['completados']} finalizados, "
            f"{stats['pendientes']} en ejecución). Puedes preguntar por 'pendientes', "
            f"'finalizados', 'carga por módulo', un módulo específico, 'análisis crítico' o 'resumen'."
        )

    return JsonResponse({
        "respuesta": respuesta,
        "metricas": stats,
    })