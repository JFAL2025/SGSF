from django.db import models


class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    contrasena = models.CharField(max_length=255)
    id_cargo = models.IntegerField()
    id_rol = models.IntegerField()
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'usuario'
        managed = False

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Cargo(models.Model):
    id_cargo = models.AutoField(primary_key=True)
    nombre_cargo = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'cargo'
        managed = False

    def __str__(self):
        return self.nombre_cargo


class Rol(models.Model):
    id_rol = models.AutoField(primary_key=True)
    nombre_rol = models.CharField(max_length=100)
    estado = models.BooleanField(default=True)

    class Meta:
        db_table = 'rol'
        managed = False

    def __str__(self):
        return self.nombre_rol


class Clase(models.Model):
    id_clase = models.AutoField(primary_key=True)
    nombre_clase = models.CharField(max_length=100)

    class Meta:
        db_table = 'clase'
        managed = False

    def __str__(self):
        return self.nombre_clase


class Peligro(models.Model):
    id_peligro = models.AutoField(primary_key=True)
    nombre_peligro = models.CharField(max_length=255)
    id_clase = models.IntegerField()

    class Meta:
        db_table = 'peligro'
        managed = False

    def __str__(self):
        return self.nombre_peligro


class ReporteRiesgo(models.Model):
    id_reporte_riesgo = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_clase = models.IntegerField()
    id_peligro = models.IntegerField(blank=True, null=True)
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)
    
    origen_mejora_riesgo = models.TextField(blank=True, null=True)
    riesgos = models.TextField(blank=True, null=True)
    actividad = models.TextField(blank=True, null=True)
    areas_trabajo = models.TextField(blank=True, null=True)
    lugar = models.TextField(blank=True, null=True)
    
    exposicion_inicial = models.IntegerField(blank=True, null=True)
    posibilidad_inicial = models.IntegerField(blank=True, null=True)
    probabilidad_inicial = models.IntegerField(blank=True, null=True)
    severidad_inicial = models.IntegerField(blank=True, null=True)
    nivel_riesgo_inicial = models.CharField(max_length=50, blank=True, null=True)
    
    requisitos_legales = models.TextField(blank=True, null=True)
    
    eliminacion_sustitucion = models.TextField(blank=True, null=True)
    infraestructura = models.TextField(blank=True, null=True)
    inspeccion = models.TextField(blank=True, null=True)
    senalizacion = models.TextField(blank=True, null=True)
    procedimientos = models.TextField(blank=True, null=True)
    formacion = models.TextField(blank=True, null=True)
    epp = models.TextField(blank=True, null=True)
    otros = models.TextField(blank=True, null=True)
    
    exposicion_residual = models.IntegerField(blank=True, null=True)
    posibilidad_residual = models.IntegerField(blank=True, null=True)
    probabilidad_residual = models.IntegerField(blank=True, null=True)
    severidad_residual = models.IntegerField(blank=True, null=True)
    nivel_riesgo_residual = models.CharField(max_length=50, blank=True, null=True)
    
    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'reporte_riesgo'
        managed = False


class LeccionAprendida(models.Model):
    id_leccion = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)
    
    descripcion_situacion = models.TextField(blank=True, null=True)
    impacto_situacion = models.TextField(blank=True, null=True)
    recomendacion = models.TextField(blank=True, null=True)
    
    accion_a_tomar = models.TextField(blank=True, null=True)
    responsable_aplicar = models.CharField(max_length=255, blank=True, null=True)
    fecha_aplicacion = models.DateField(blank=True, null=True)
    criterio_eficacia = models.TextField(blank=True, null=True)
    justificacion = models.TextField(blank=True, null=True)
    
    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'lecciones_aprendidas'
        managed = False

    def __str__(self):
        return f"Lección {self.id_leccion}"


class SalidaNoConforme(models.Model):
    id_snc = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)
    
    origen_mejora_snc = models.TextField(blank=True, null=True)
    mejora_snc = models.TextField(blank=True, null=True)
    descripcion_situacion_snc = models.TextField(blank=True, null=True)
    impacto_situacion_snc = models.TextField(blank=True, null=True)
    recomendacion_snc = models.TextField(blank=True, null=True)
    
    accion_a_tomar_snc = models.TextField(blank=True, null=True)
    responsable_verificacion = models.CharField(max_length=255, blank=True, null=True)
    fecha_verificacion = models.DateField(blank=True, null=True)
    fecha_aplicacion = models.DateField(blank=True, null=True)
    justificacion_snc = models.TextField(blank=True, null=True)
    resultado_verificacion_eficacia = models.TextField(blank=True, null=True)
    
    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'salidas_no_conformes'
        managed = False

    def __str__(self):
        return f"SNC {self.id_snc}"


class PlanCambio(models.Model):
    id_plan_cambio = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)
    
    nombre_proyecto = models.TextField(blank=True, null=True)
    objetivo = models.TextField(blank=True, null=True)
    descripcion_cambio = models.TextField(blank=True, null=True)
    beneficios_esperados = models.TextField(blank=True, null=True)
    fecha_inicio = models.DateField(blank=True, null=True)
    cronograma = models.TextField(blank=True, null=True)
    presupuesto = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    estado_aprobacion = models.CharField(max_length=50, blank=True, null=True)
    respaldo_aprobacion = models.TextField(blank=True, null=True)
    respaldo_cambio = models.TextField(blank=True, null=True)
    
    justificacion_resultado_eficacia = models.TextField(blank=True, null=True)
    resultado_verificacion_eficacia = models.TextField(blank=True, null=True)
    fecha_revision_eficacia = models.DateField(blank=True, null=True)
    
    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'plan_cambios'
        managed = False

    def __str__(self):
        return f"Plan de Cambio {self.id_plan_cambio}"


class NoConformidad(models.Model):
    id_nc = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)

    descripcion_nc = models.TextField(blank=True, null=True)
    causa_raiz = models.TextField(blank=True, null=True)
    accion_a_tomar_nc = models.TextField(blank=True, null=True)
    acciones_correctivas = models.TextField(blank=True, null=True)
    responsable_verificacion_nc = models.CharField(max_length=255, blank=True, null=True)
    metodo_verificacion_eficacia = models.TextField(blank=True, null=True)
    criterio_eficacia_nc = models.TextField(blank=True, null=True)
    fecha_limite_verificacion = models.DateField(blank=True, null=True)

    revisor_eficacia_designado = models.CharField(max_length=255, blank=True, null=True)
    fecha_revision_eficacia = models.DateField(blank=True, null=True)
    resultado_verificacion_eficacia = models.TextField(blank=True, null=True)
    justificacion_resultado_eficacia = models.TextField(blank=True, null=True)

    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'no_conformidades'
        managed = False

    def __str__(self):
        return f"NC {self.id_nc}"


class OportunidadMejora(models.Model):
    id_om = models.AutoField(primary_key=True)
    id_usuario = models.IntegerField()
    id_coordinador_asignado = models.IntegerField(blank=True, null=True)
    
    descripcion_om = models.TextField(blank=True, null=True)
    beneficios_esperados_om = models.TextField(blank=True, null=True)
    viabilidad_tecnica_economica = models.TextField(blank=True, null=True)
    restricciones_normativas_legales = models.TextField(blank=True, null=True)
    deseabilidad_para_fo = models.TextField(blank=True, null=True)
    
    acciones_a_tomar_om = models.TextField(blank=True, null=True)
    fecha_aplicacion_om = models.DateField(blank=True, null=True)
    metodo_verificacion_eficacia_om = models.TextField(blank=True, null=True)
    criterio_eficacia_om = models.TextField(blank=True, null=True)
    verificador_eficacia_designado = models.CharField(max_length=255, blank=True, null=True)
    fecha_verificacion_eficacia_om = models.DateField(blank=True, null=True)
    resultado_verificacion_eficacia_om = models.TextField(blank=True, null=True)
    justificacion_resultado_eficacia_om = models.TextField(blank=True, null=True)
    
    estado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'oportunidades_mejora'
        managed = False

    def __str__(self):
        return f"OM {self.id_om}"