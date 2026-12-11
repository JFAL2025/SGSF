from F37.infrastructure.repositories import (
    UsuarioRepository, 
    CargoRepository, 
    RolRepository, 
    ReporteRiesgoRepository,
    ClaseRepository,
    PeligroRepository,
    LeccionAprendidaRepository,
    SalidaNoConformeRepository,
    PlanCambioRepository,NoConformidadRepository,OportunidadMejoraRepository
)
from django.contrib.auth.hashers import make_password, check_password


class UsuarioService:
    def __init__(self):
        self.repo = UsuarioRepository()

    def listar(self):
        return self.repo.listar()

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        if "contrasena" in data and data["contrasena"]:
            data["contrasena"] = make_password(data["contrasena"])
        return self.repo.crear(data)

    def actualizar(self, id, data):
        if "contrasena" in data and data["contrasena"]:
            data["contrasena"] = make_password(data["contrasena"])
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


class AuthService:
    def __init__(self):
        self.repo = UsuarioRepository()

    def login(self, correo: str, contrasena: str):
        user = self.repo.buscar_por_correo(correo)
        
        if not user:
            return None
        if not user.get("estado"):
            return None

        hash_guardado = user["contrasena"]
        
        if hash_guardado.startswith("pbkdf2_"):
            if not check_password(contrasena, hash_guardado):
                return None
        else:
            if hash_guardado != contrasena:
                return None

        user.pop("contrasena", None)
        return user


class CargoService:
    def __init__(self):
        self.repo = CargoRepository()

    def listar(self):
        return self.repo.listar()


class RolService:
    def __init__(self):
        self.repo = RolRepository()

    def listar(self):
        return self.repo.listar()


class ReporteRiesgoService:
    def __init__(self):
        self.repo = ReporteRiesgoRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


class ClaseService:
    def __init__(self):
        self.repo = ClaseRepository()

    def listar(self):
        return self.repo.listar()


class PeligroService:
    def __init__(self):
        self.repo = PeligroRepository()

    def listar(self):
        return self.repo.listar()


class LeccionAprendidaService:
    def __init__(self):
        self.repo = LeccionAprendidaRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


class SalidaNoConformeService:
    def __init__(self):
        self.repo = SalidaNoConformeRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


class PlanCambioService:
    def __init__(self):
        self.repo = PlanCambioRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


class NoConformidadService:
    def __init__(self):
        self.repo = NoConformidadRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)
    from F37.infrastructure.repositories import (
    UsuarioRepository, CargoRepository, RolRepository, 
    ClaseRepository, PeligroRepository,
    ReporteRiesgoRepository, LeccionAprendidaRepository,
    SalidaNoConformeRepository, PlanCambioRepository,
    NoConformidadRepository
)
from django.contrib.auth.hashers import make_password, check_password


# ==========================================
# --- USUARIO ---
# ==========================================
class UsuarioService:
    def __init__(self):
        self.repo = UsuarioRepository()

    def listar(self):
        return self.repo.listar()

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        if "contrasena" in data and data["contrasena"]:
            data["contrasena"] = make_password(data["contrasena"])
        return self.repo.crear(data)

    def actualizar(self, id, data):
        if "contrasena" in data and data["contrasena"]:
            data["contrasena"] = make_password(data["contrasena"])
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


class AuthService:
    def __init__(self):
        self.repo = UsuarioRepository()

    def login(self, correo: str, contrasena: str):
        user = self.repo.buscar_por_correo(correo)
        
        if not user:
            return None
        if not user.get("estado"):
            return None

        hash_guardado = user["contrasena"]
        
        if hash_guardado.startswith("pbkdf2_"):
            if not check_password(contrasena, hash_guardado):
                return None
        else:
            if hash_guardado != contrasena:
                return None

        user.pop("contrasena", None)
        return user


# ==========================================
# --- CARGO ---
# ==========================================
class CargoService:
    def __init__(self):
        self.repo = CargoRepository()

    def listar(self):
        return self.repo.listar()

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        return self.repo.crear(data)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


# ==========================================
# --- ROL ---
# ==========================================
class RolService:
    def __init__(self):
        self.repo = RolRepository()

    def listar(self):
        return self.repo.listar()

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        return self.repo.crear(data)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


# ==========================================
# --- CLASE ---
# ==========================================
class ClaseService:
    def __init__(self):
        self.repo = ClaseRepository()

    def listar(self):
        return self.repo.listar()

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        return self.repo.crear(data)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


# ==========================================
# --- PELIGRO ---
# ==========================================
class PeligroService:
    def __init__(self):
        self.repo = PeligroRepository()

    def listar(self):
        return self.repo.listar()

    def listar_por_clase(self, id_clase):
        return self.repo.listar_por_clase(id_clase)

    def obtener(self, id):
        return self.repo.obtener(id)

    def crear(self, data):
        return self.repo.crear(data)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)

    def borrar(self, id):
        return self.repo.borrar(id)


# ==========================================
# --- REPORTE RIESGO ---
# ==========================================
class ReporteRiesgoService:
    def __init__(self):
        self.repo = ReporteRiesgoRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


# ==========================================
# --- LECCIÓN APRENDIDA ---
# ==========================================
class LeccionAprendidaService:
    def __init__(self):
        self.repo = LeccionAprendidaRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


# ==========================================
# --- SALIDA NO CONFORME ---
# ==========================================
class SalidaNoConformeService:
    def __init__(self):
        self.repo = SalidaNoConformeRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


# ==========================================
# --- PLAN DE CAMBIO ---
# ==========================================
class PlanCambioService:
    def __init__(self):
        self.repo = PlanCambioRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)


# ==========================================
# --- NO CONFORMIDAD ---
# ==========================================
class NoConformidadService:
    def __init__(self):
        self.repo = NoConformidadRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)

    
    


# ... (tus servicios anteriores)

class OportunidadMejoraService:
    def __init__(self):
        self.repo = OportunidadMejoraRepository()

    def crear(self, data):
        return self.repo.crear(data)

    def listar_por_usuario(self, id_usuario):
        return self.repo.listar_por_usuario(id_usuario)

    def listar_todos(self):
        return self.repo.listar_todos()

    def obtener(self, id):
        return self.repo.obtener(id)

    def actualizar(self, id, data):
        return self.repo.actualizar(id, data)