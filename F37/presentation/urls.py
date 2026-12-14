from django.urls import path
from .views import (
    usuario_list_create, 
    usuario_detail, 
    usuario_panel_html, 
    login_view, 
    logout_view, 
    admin_usuarios_view,
    editar_usuario_view, 
    eliminar_usuario_view,
    reportes_view,
    nuevo_reporte_riesgo_view,
    api_peligros_por_clase,
    completar_reporte_coordinador_view,
    nueva_leccion_aprendida_view,
    completar_leccion_coordinador_view,
    nueva_salida_no_conforme_view,
    completar_salida_no_conforme_view,
    nuevo_plan_cambio_view,
    completar_plan_cambio_view,
    notificaciones_view,
    nueva_no_conformidad_view,
    completar_no_conformidad_view,
    nueva_oportunidad_mejora_view,
    completar_oportunidad_mejora_view,
    admin_clases_view,
    editar_clase_view,
    eliminar_clase_view,
    admin_peligros_view,
    editar_peligro_view,
    eliminar_peligro_view,
    admin_cargos_view,
    editar_cargo_view,
    eliminar_cargo_view,
    dashboard_view,
    admin_roles_view,
    editar_rol_view,
    eliminar_rol_view,
    agente_sgsf_view,          # <-- NUEVO
)

urlpatterns = [
    # ==========================================
    # --- API ---
    # ==========================================
    path('usuario/', usuario_list_create),
    path('usuario/<int:id>/', usuario_detail),
    path('api/peligros/<int:id_clase>/', api_peligros_por_clase, name='api_peligros'),

    # ==========================================
    # --- AUTENTICACIÓN Y SESIÓN ---
    # ==========================================
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('usuarios/', usuario_panel_html, name='usuario_panel'),
    path('notificaciones/', notificaciones_view, name='notificaciones'),

    # ==========================================
    # --- REPORTES DE RIESGO ---
    # ==========================================
    path('reportes/', reportes_view, name='reportes'),
    path('reporte-riesgo/nuevo/', nuevo_reporte_riesgo_view, name='nuevo_reporte_riesgo'),
    path('reporte/<int:id_reporte>/completar/', completar_reporte_coordinador_view, name='completar_reporte'),

    # ==========================================
    # --- LECCIONES APRENDIDAS ---
    # ==========================================
    path('leccion-aprendida/nueva/', nueva_leccion_aprendida_view, name='nueva_leccion_aprendida'),
    path('leccion-aprendida/<int:id_leccion>/completar/', completar_leccion_coordinador_view, name='completar_leccion'),

    # ==========================================
    # --- SALIDAS NO CONFORMES ---
    # ==========================================
    path('salida-no-conforme/nueva/', nueva_salida_no_conforme_view, name='nueva_salida_no_conforme'),
    path('salida-no-conforme/<int:id_snc>/completar/', completar_salida_no_conforme_view, name='completar_salida_no_conforme'),

    # ==========================================
    # --- PLANES DE CAMBIO ---
    # ==========================================
    path('plan-cambio/nuevo/', nuevo_plan_cambio_view, name='nuevo_plan_cambio'),
    path('plan-cambio/<int:id_plan_cambio>/completar/', completar_plan_cambio_view, name='completar_plan_cambio'),

    # ==========================================
    # --- NO CONFORMIDAD ---
    # ==========================================
    path('no-conformidad/nueva/', nueva_no_conformidad_view, name='nueva_no_conformidad'),
    path('no-conformidad/<int:id_nc>/completar/', completar_no_conformidad_view, name='completar_no_conformidad'),

    # ==========================================
    # --- OPORTUNIDAD DE MEJORA ---
    # ==========================================
    path('oportunidad-mejora/nueva/', nueva_oportunidad_mejora_view, name='nueva_oportunidad_mejora'),
    path('oportunidad-mejora/<int:id_om>/completar/', completar_oportunidad_mejora_view, name='completar_oportunidad_mejora'),

    # ==========================================
    # --- DASHBOARD Y AGENTE ---
    # ==========================================
    path('dashboard/', dashboard_view, name='dashboard'),
    path('agente/consultar/', agente_sgsf_view, name='agente_sgsf'),  # <-- NUEVO

    # ==========================================
    # --- CRUD ADMIN: USUARIOS ---
    # ==========================================
    path('admin-usuarios/', admin_usuarios_view, name='admin_usuarios'),
    path('admin-usuarios/editar/<int:id>/', editar_usuario_view, name='editar_usuario'),
    path('admin-usuarios/eliminar/<int:id>/', eliminar_usuario_view, name='eliminar_usuario'),

    # ==========================================
    # --- CRUD ADMIN: CARGOS ---
    # ==========================================
    path('admin-cargos/', admin_cargos_view, name='admin_cargos'),
    path('admin-cargos/editar/<int:id_cargo>/', editar_cargo_view, name='editar_cargo'),
    path('admin-cargos/eliminar/<int:id_cargo>/', eliminar_cargo_view, name='eliminar_cargo'),

    # ==========================================
    # --- CRUD ADMIN: ROLES ---
    # ==========================================
    path('admin-roles/', admin_roles_view, name='admin_roles'),
    path('admin-roles/editar/<int:id_rol>/', editar_rol_view, name='editar_rol'),
    path('admin-roles/eliminar/<int:id_rol>/', eliminar_rol_view, name='eliminar_rol'),

    # ==========================================
    # --- CRUD ADMIN: CLASES ---
    # ==========================================
    path('admin-clases/', admin_clases_view, name='admin_clases'),
    path('admin-clases/editar/<int:id_clase>/', editar_clase_view, name='editar_clase'),
    path('admin-clases/eliminar/<int:id_clase>/', eliminar_clase_view, name='eliminar_clase'),

    # ==========================================
    # --- CRUD ADMIN: PELIGROS ---
    # ==========================================
    path('admin-peligros/', admin_peligros_view, name='admin_peligros'),
    path('admin-peligros/editar/<int:id_peligro>/', editar_peligro_view, name='editar_peligro'),
    path('admin-peligros/eliminar/<int:id_peligro>/', eliminar_peligro_view, name='eliminar_peligro'),
]