from F37.infrastructure.models import (
    Usuario, Cargo, Rol, ReporteRiesgo, Clase, Peligro, 
    LeccionAprendida, SalidaNoConforme, PlanCambio, NoConformidad,
    OportunidadMejora
)


# ==========================================
# --- USUARIO ---
# ==========================================
class UsuarioRepository:
    def listar(self):
        return list(Usuario.objects.values())

    def obtener(self, id):
        return Usuario.objects.filter(id_usuario=id).values().first()

    def crear(self, data):
        obj = Usuario.objects.create(**data)
        return Usuario.objects.filter(id_usuario=obj.id_usuario).values().first()

    def actualizar(self, id, data):
        Usuario.objects.filter(id_usuario=id).update(**data)
        return self.obtener(id)

    def borrar(self, id):
        Usuario.objects.filter(id_usuario=id).delete()
        return True

    def buscar_por_correo(self, correo):
        return Usuario.objects.filter(correo=correo).values().first()


# ==========================================
# --- CARGO ---
# ==========================================
class CargoRepository:
    def listar(self):
        return list(Cargo.objects.values())

    def obtener(self, id):
        return Cargo.objects.filter(id_cargo=id).values().first()

    def crear(self, data):
        obj = Cargo.objects.create(**data)
        return Cargo.objects.filter(id_cargo=obj.id_cargo).values().first()

    def actualizar(self, id, data):
        Cargo.objects.filter(id_cargo=id).update(**data)
        return self.obtener(id)

    def borrar(self, id):
        Cargo.objects.filter(id_cargo=id).delete()
        return True


# ==========================================
# --- ROL ---
# ==========================================
class RolRepository:
    def listar(self):
        return list(Rol.objects.values())

    def obtener(self, id):
        return Rol.objects.filter(id_rol=id).values().first()

    def crear(self, data):
        obj = Rol.objects.create(**data)
        return Rol.objects.filter(id_rol=obj.id_rol).values().first()

    def actualizar(self, id, data):
        Rol.objects.filter(id_rol=id).update(**data)
        return self.obtener(id)

    def borrar(self, id):
        Rol.objects.filter(id_rol=id).delete()
        return True


# ==========================================
# --- CLASE ---
# ==========================================
class ClaseRepository:
    def listar(self):
        return list(Clase.objects.values())

    def obtener(self, id):
        return Clase.objects.filter(id_clase=id).values().first()

    def crear(self, data):
        obj = Clase.objects.create(**data)
        return Clase.objects.filter(id_clase=obj.id_clase).values().first()

    def actualizar(self, id, data):
        Clase.objects.filter(id_clase=id).update(**data)
        return self.obtener(id)

    def borrar(self, id):
        Clase.objects.filter(id_clase=id).delete()
        return True


# ==========================================
# --- PELIGRO ---
# ==========================================
class PeligroRepository:
    def listar(self):
        return list(Peligro.objects.values())

    def obtener(self, id):
        return Peligro.objects.filter(id_peligro=id).values().first()

    def crear(self, data):
        obj = Peligro.objects.create(**data)
        return Peligro.objects.filter(id_peligro=obj.id_peligro).values().first()

    def actualizar(self, id, data):
        Peligro.objects.filter(id_peligro=id).update(**data)
        return self.obtener(id)

    def borrar(self, id):
        Peligro.objects.filter(id_peligro=id).delete()
        return True

    def listar_por_clase(self, id_clase):
        return list(Peligro.objects.filter(id_clase=id_clase).values())


# ==========================================
# --- REPORTE RIESGO ---
# ==========================================
class ReporteRiesgoRepository:
    def crear(self, data):
        obj = ReporteRiesgo.objects.create(**data)
        return obj.id_reporte_riesgo

    def listar_por_usuario(self, id_usuario):
        return list(ReporteRiesgo.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(ReporteRiesgo.objects.all().values())

    def obtener(self, id):
        return ReporteRiesgo.objects.filter(id_reporte_riesgo=id).values().first()

    def actualizar(self, id, data):
        ReporteRiesgo.objects.filter(id_reporte_riesgo=id).update(**data)
        return self.obtener(id)


# ==========================================
# --- LECCIÓN APRENDIDA ---
# ==========================================
class LeccionAprendidaRepository:
    def crear(self, data):
        obj = LeccionAprendida.objects.create(**data)
        return obj.id_leccion

    def listar_por_usuario(self, id_usuario):
        return list(LeccionAprendida.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(LeccionAprendida.objects.all().values())

    def obtener(self, id):
        return LeccionAprendida.objects.filter(id_leccion=id).values().first()

    def actualizar(self, id, data):
        LeccionAprendida.objects.filter(id_leccion=id).update(**data)
        return self.obtener(id)


# ==========================================
# --- SALIDA NO CONFORME ---
# ==========================================
class SalidaNoConformeRepository:
    def crear(self, data):
        obj = SalidaNoConforme.objects.create(**data)
        return obj.id_snc

    def listar_por_usuario(self, id_usuario):
        return list(SalidaNoConforme.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(SalidaNoConforme.objects.all().values())

    def obtener(self, id):
        return SalidaNoConforme.objects.filter(id_snc=id).values().first()

    def actualizar(self, id, data):
        SalidaNoConforme.objects.filter(id_snc=id).update(**data)
        return self.obtener(id)


# ==========================================
# --- PLAN DE CAMBIO ---
# ==========================================
class PlanCambioRepository:
    def crear(self, data):
        obj = PlanCambio.objects.create(**data)
        return obj.id_plan_cambio

    def listar_por_usuario(self, id_usuario):
        return list(PlanCambio.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(PlanCambio.objects.all().values())

    def obtener(self, id):
        return PlanCambio.objects.filter(id_plan_cambio=id).values().first()

    def actualizar(self, id, data):
        PlanCambio.objects.filter(id_plan_cambio=id).update(**data)
        return self.obtener(id)


# ==========================================
# --- NO CONFORMIDAD ---
# ==========================================
class NoConformidadRepository:
    def crear(self, data):
        obj = NoConformidad.objects.create(**data)
        return obj.id_nc

    def listar_por_usuario(self, id_usuario):
        return list(NoConformidad.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(NoConformidad.objects.all().values())

    def obtener(self, id):
        return NoConformidad.objects.filter(id_nc=id).values().first()

    def actualizar(self, id, data):
        NoConformidad.objects.filter(id_nc=id).update(**data)
        return self.obtener(id)


# ==========================================
# --- OPORTUNIDAD DE MEJORA ---
# ==========================================
class OportunidadMejoraRepository:
    def crear(self, data):
        obj = OportunidadMejora.objects.create(**data)
        return obj.id_om

    def listar_por_usuario(self, id_usuario):
        return list(OportunidadMejora.objects.filter(id_usuario=id_usuario).values())

    def listar_todos(self):
        return list(OportunidadMejora.objects.all().values())

    def obtener(self, id):
        return OportunidadMejora.objects.filter(id_om=id).values().first()

    def actualizar(self, id, data):
        OportunidadMejora.objects.filter(id_om=id).update(**data)
        return self.obtener(id)