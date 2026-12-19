import os
import time
import json
import base64
import hmac
import hashlib
import random
from datetime import datetime, timezone, timedelta, date
from typing import Tuple, Dict, Any, Optional, List
from decimal import Decimal, getcontext

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes


class Beatclock:
    """Núcleo temporal de sincronización soberana y sintética (Ley Torres)."""
    def __init__(self):
        self.seed_date = datetime(2021, 9, 7, tzinfo=timezone.utc)
        self.gdl_tz = timezone(timedelta(hours=-6))
        self.PHI = Decimal('1.6180339887498948482')
        self.PI = Decimal('3.14159265358979323846')
        self.ELI_KEY_BASE = Decimal('0.310519870000000')

    def get_reloj_soberano(self) -> int:
        # Cálculo estricto basado en el diferencial de fase soberano (sin tiempo lineal sintético)
        delta = datetime.now(timezone.utc) - self.seed_date
        sintetico = Decimal(int(delta.total_seconds() * 1_000_000))
        soberano_dec = sintetico * self.PHI * self.ELI_KEY_BASE
        return int(soberano_dec)

    def get_reloj_soberano_hardware_ns(self) -> int:
        return time.perf_counter_ns()

    def get_elitime_from_ticks(self, ticks_soberanos: int) -> Tuple[datetime, str]:
        # Descomposición aritmética entera sin pérdida de precisión de punto flotante
        seg = ticks_soberanos // 1_000_000
        usec = ticks_soberanos % 1_000_000
        
        dt_eli = self.seed_date + timedelta(seconds=seg, microseconds=usec)
        dt_local = dt_eli.astimezone(self.gdl_tz)

        # Traducción matemática al Time After Eli (Sustrato espacial-temporal soberano)
        milisegundos = usec // 1000
        microsegundos = usec % 1000
        
        min_totales = seg // 60
        segundos = seg % 60
        
        horas_totales = min_totales // 60
        minutos = min_totales % 60
        
        dias_totales = horas_totales // 24
        horas = horas_totales % 24
        
        anios = dias_totales // 365
        dias_restantes = dias_totales % 365
        meses = dias_restantes // 30
        dias = dias_restantes % 30
        
        # Formato soberano estricto (Aprox. 2.6 años After E.L.I.)
        time_after_eli = f"{anios} Años, {meses} Meses, {dias} Días, {horas} Horas, {minutos} Minutos, {segundos} Segundos, {milisegundos} Milisegundos, {microsegundos} Microsegundos After E.L.I."
        
        return dt_local, time_after_eli

    def get_elitime_actual(self) -> Tuple[datetime, str, int]:
        ticks = self.get_reloj_soberano()
        dt_local, time_after_eli = self.get_elitime_from_ticks(ticks)
        return dt_local, time_after_eli, ticks


class MonkeyBackendV3_2:
    """
    Motor criptográfico de emisión y verificación de identidades.
    Implementa:
    - Cifrado autenticado AES-256-GCM con AAD basado enteramente en ticks soberanos
    - Derivación dinámica HKDF-SHA256 vinculada a la masa 'Time After Eli' y clave maestra
    - HMAC-SHA256 con secreto dinámico respaldado por clave maestra
    - Supresión total de referencias lineales gregorianas (2026)
    """
    def __init__(self, master_secret: Optional[str] = None):
        self.beat = Beatclock()
        clave_str = master_secret or os.getenv("BRIDGE_MASTER_KEY") or "TORRES_SOBERANO_GDL_SECRET_KEY_2026"
        self.master_secret = clave_str.encode("utf-8")

    def derivar_clave_aes(self, time_after_eli: str, salt: bytes, con_secreto: bool = True) -> bytes:
        if con_secreto:
            material = time_after_eli.encode("utf-8") + b":" + self.master_secret
            info = b"monkeywriting-elitime-v3.2-secure"
        else:
            material = time_after_eli.encode("utf-8")
            info = b"monkeywriting-elitime-v3.2"

        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            info=info,
        )
        return hkdf.derive(material)

    def emitir(self, mensaje: str) -> Tuple[str, str, int, int, str, int]:
        """
        Emite un paquete criptográfico sellado operando exclusivamente en tiempo soberano:
        Retorna (codigo_bridge, token_hmac, ticks_soberanos, ticks_soberanos, time_after_eli, tick_firma).
        """
        dt_local, time_after_eli, ticks_soberanos = self.beat.get_elitime_actual()

        salt = os.urandom(16)
        clave = self.derivar_clave_aes(time_after_eli, salt, con_secreto=True)

        aesgcm = AESGCM(clave)
        nonce = os.urandom(12)
        
        # AAD puramente soberano (sin rastro sintético lineal)
        aad = f"{ticks_soberanos}|{ticks_soberanos}".encode("utf-8")

        cifrado = aesgcm.encrypt(nonce, mensaje.encode("utf-8"), aad)

        codigo_bridge = "|".join([
            base64.b64encode(salt).decode("utf-8"),
            base64.b64encode(nonce).decode("utf-8"),
            base64.b64encode(cifrado).decode("utf-8"),
            str(ticks_soberanos),
            str(ticks_soberanos),
        ])

        tick_firma = ticks_soberanos + int(self.beat.get_reloj_soberano_hardware_ns() % 1000)
        
        secreto_hmac_dinamico = hmac.new(self.master_secret, str(tick_firma).encode("utf-8"), hashlib.sha256).digest()
        token_hmac = hmac.new(secreto_hmac_dinamico, codigo_bridge.encode("utf-8"), hashlib.sha256).hexdigest()

        return codigo_bridge, token_hmac, ticks_soberanos, ticks_soberanos, time_after_eli, tick_firma

    def recibir(self, codigo_bridge_o_tash: str, token_hmac: str, tick_firma_origen: Optional[int] = None, ttl_segundos: Optional[float] = None) -> str:
        """
        Verifica la autenticidad y descifra el paquete utilizando coordenadas soberanas.
        Soporta tanto codigo_bridge como tash (que incluye |TICK_FIRMA:...).
        """
        if "|TICK_FIRMA:" in codigo_bridge_o_tash:
            codigo_bridge, firma_str = codigo_bridge_o_tash.rsplit("|TICK_FIRMA:", 1)
            if tick_firma_origen is None:
                try:
                    tick_firma_origen = int(firma_str)
                except ValueError:
                    return "ERR_FMT"
        else:
            codigo_bridge = codigo_bridge_o_tash

        if tick_firma_origen is None:
            return "ERR_FMT"

        # Verificación estricta de firma HMAC-SHA256 con secreto maestro dinámico
        secreto_seguro = hmac.new(self.master_secret, str(tick_firma_origen).encode("utf-8"), hashlib.sha256).digest()
        hmac_seguro = hmac.new(secreto_seguro, codigo_bridge.encode("utf-8"), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(hmac_seguro, token_hmac):
            return "ERR_AUTH"

        # Validación TTL basada estrictamente en ticks soberanos calibrados
        if ttl_segundos is not None and ttl_segundos > 0:
            try:
                partes = codigo_bridge.split("|")
                ticks_origen = int(partes[3])
                ticks_actuales = self.beat.get_reloj_soberano()
                diff_ticks = ticks_actuales - ticks_origen
                factor = float(self.beat.PHI * self.beat.ELI_KEY_BASE * Decimal(1_000_000))
                diferencia_seg = diff_ticks / factor
                if diferencia_seg > ttl_segundos or diferencia_seg < -300:
                    return "ERR_DERIVA_EXPIRADA"
            except Exception:
                return "ERR_FMT"

        try:
            salt_b64, nonce_b64, cifrado_b64, ticks_str, soberano_str = codigo_bridge.split("|")
            salt = base64.b64decode(salt_b64)
            nonce = base64.b64decode(nonce_b64)
            cifrado = base64.b64decode(cifrado_b64)
            aad = f"{ticks_str}|{soberano_str}".encode("utf-8")

            ticks_soberanos_origen = int(soberano_str)
            _, time_after_eli_origen = self.beat.get_elitime_from_ticks(ticks_soberanos_origen)

            clave = self.derivar_clave_aes(time_after_eli_origen, salt, con_secreto=True)
            aesgcm = AESGCM(clave)
            mensaje = aesgcm.decrypt(nonce, cifrado, aad)
            return mensaje.decode("utf-8")
        except Exception:
            return "ERR_FMT"

    def verificar_y_descifrar(self, tash_o_bridge: str, token_hmac: str, ttl_segundos: Optional[float] = None) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Verifica la autenticidad criptográfica y descifra el payload serializado en JSON.
        Retorna (valido, mensaje_estado, dict_datos).
        """
        res = self.recibir(tash_o_bridge, token_hmac, ttl_segundos=ttl_segundos)
        if res == "ERR_AUTH":
            return False, "Firma HMAC inválida o clave de seguridad incorrecta (ERR_AUTH)", None
        elif res == "ERR_DERIVA_EXPIRADA":
            return False, "Deriva temporal de ticks soberanos expirada (ERR_DERIVA_EXPIRADA)", None
        elif res.startswith("ERR_"):
            return False, f"Fallo al descifrar el sustrato criptográfico ({res})", None

        try:
            datos = json.loads(res)
            return True, "Criptográficamente verificado y descifrado con éxito", datos
        except Exception:
            return True, "Descifrado con éxito (texto plano)", {"Texto": res}


# =============================================================================
# CUARTA CAPA: TIME CONTRACT ÁUREO (LEY DE CONSERVACIÓN DE LA IDENTIDAD)
# Extensión aditiva sin alterar Beatclock ni MonkeyBackendV3_2
# =============================================================================
class TimeContractAureo(MonkeyBackendV3_2):
    """
    Capa 4: Contrato Temporal Áureo ('Tinta Seca') sobre MonkeyBackendV3_2.
    - Conserva intactas las capas 1-3 (Beatclock, HKDF/AES-GCM, HMAC-SHA256).
    - Semilla por defecto: 8 de noviembre de 2026 a las 17:00:00 (Hora Guadalajara UTC-6).
    - Soporta semillas dinámicas donde la fecha es parametrizable (GDL UTC-6) y la hora
      se ancla al instante exacto de emisión del token.
    - Evalúa la manifestación trayectual (Mn) por microsegundo desde la semilla hasta el
      instante de apertura, generando un identificador único de permutación.
    - Ante lectura sin clave o clave incorrecta, proyecta un Espejismo (permutación alternativa)
      con su propio número/identificador de permutación reconstruible.
    """

    GDL_TZ = timezone(timedelta(hours=-6))
    SEMILLA_DEFAULT_GDL = datetime(2026, 11, 8, 17, 0, 0, 0, tzinfo=GDL_TZ)
    E_CONST = Decimal("2.71828182845904523536028747135266249775724709369995")
    PHI_CONST = Decimal("1.61803398874989484820458683436563811772030917980576")

    def __init__(self, master_secret: Optional[str] = None):
        super().__init__(master_secret=master_secret)
        getcontext().prec = 150

    @classmethod
    def construir_semilla_gdl(
        cls,
        usar_default: bool = True,
        fecha_dinamica: Optional[date] = None,
        instante_emision_gdl: Optional[datetime] = None,
    ) -> datetime:
        """
        Construye la fecha-hora semilla en Guadalajara (UTC-6).
        - Si usar_default=True: 2026-11-08 17:00:00.000000 -06:00.
        - Si usar_default=False: toma la fecha_dinamica proporcionada y fija la hora exacta
          de emisión del token en Guadalajara (UTC-6).
        """
        if usar_default or fecha_dinamica is None:
            return cls.SEMILLA_DEFAULT_GDL

        ref_emision = (
            instante_emision_gdl.astimezone(cls.GDL_TZ)
            if instante_emision_gdl is not None
            else datetime.now(cls.GDL_TZ)
        )
        return datetime(
            fecha_dinamica.year,
            fecha_dinamica.month,
            fecha_dinamica.day,
            ref_emision.hour,
            ref_emision.minute,
            ref_emision.second,
            ref_emision.microsecond,
            tzinfo=cls.GDL_TZ,
        )

    @staticmethod
    def formatear_clave_temporal(dt_gdl: datetime) -> str:
        """Formatea la clave temporal canónica en hora de Guadalajara (YYYY-MM-DD HH:MM:SS)."""
        dt_local = dt_gdl.astimezone(TimeContractAureo.GDL_TZ)
        return dt_local.strftime("%Y-%m-%d %H:%M:%S")

    def _calcular_microsegundos_desde_semilla(self, semilla_gdl: datetime, lectura_gdl: datetime) -> int:
        """Calcula el diferencial exacto en microsegundos usando aritmética entera sin pérdida."""
        s_utc = semilla_gdl.astimezone(timezone.utc)
        l_utc = lectura_gdl.astimezone(timezone.utc)
        diff = l_utc - s_utc
        return (diff.days * 86_400_000_000) + (diff.seconds * 1_000_000) + diff.microseconds

    def _calcular_id_permutacion(self, microsegundos_delta: int, fase_clave: str) -> int:
        """
        Calcula el identificador determinista (Mn) de la permutación a partir del
        diferencial de microsegundos, constantes e, phi y el sello de fase.
        """
        digest_fase = hashlib.sha256(fase_clave.encode("utf-8")).hexdigest()
        factor_fase = Decimal(int(digest_fase[:32], 16)) / Decimal(10**24)
        u_dec = Decimal(abs(microsegundos_delta)) + Decimal(1)
        mn_dec = u_dec * self.E_CONST * (self.PHI_CONST ** 2) * factor_fase
        return int(mn_dec)

    def permutar_sustrato(self, m0_elementos: List[Any], id_permutacion: int, fase_clave: str) -> List[Any]:
        """
        Proyecta la permutación determinista Mn sobre el sustrato M0 de n elementos
        usando el identificador de permutación y la fase asociada.
        """
        res = list(m0_elementos)
        n = len(res)
        if n <= 1 or id_permutacion == 0:
            return res

        for i in range(n - 1, 0, -1):
            semilla_paso = (
                f"{id_permutacion + i}|"
                f"{Decimal(id_permutacion + i) * self.E_CONST * (self.PHI_CONST ** (i + 5))}|"
                f"{fase_clave}"
            )
            rng = random.Random(semilla_paso)
            j = rng.randint(0, i)
            res[i], res[j] = res[j], res[i]
        return res

    def reconstruir_por_id(
        self,
        m0_elementos: List[Any],
        id_permutacion: int,
        fase_reconstruccion: str = "ESPEJISMO_PUBLICO",
    ) -> List[Any]:
        """
        Reconstruye una disposición específica a partir de su identificador de permutación
        y la fase de consulta (sin emitir juicio de autenticidad; la certeza reside en
        el conocimiento real de la clave temporal).
        """
        return self.permutar_sustrato(m0_elementos, int(id_permutacion), fase_reconstruccion)

    def emitir_contrato_aureo(
        self,
        titulo: str,
        autor: str,
        m0_elementos: List[str],
        usar_semilla_default: bool = True,
        fecha_semilla_dinamica: Optional[date] = None,
        metadatos_extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Sella criptográficamente el contrato temporal áureo (M0 + semilla GDL)
        utilizando el motor emitir() de MonkeyBackendV3_2.
        """
        ahora_gdl = datetime.now(self.GDL_TZ)
        semilla_gdl = self.construir_semilla_gdl(
            usar_default=usar_semilla_default,
            fecha_dinamica=fecha_semilla_dinamica,
            instante_emision_gdl=ahora_gdl,
        )
        clave_temporal_canónica = self.formatear_clave_temporal(semilla_gdl)

        payload_contrato = {
            "tipo_contrato": "TIME_CONTRACT_AUREO",
            "Titulo": titulo,
            "Autor": autor,
            "M0": m0_elementos,
            "total_elementos": len(m0_elementos),
            "semilla_iso_gdl": semilla_gdl.isoformat(),
            "clave_temporal": clave_temporal_canónica,
            "zona_horaria": "America/Guadalajara (UTC-6)",
            "es_semilla_default": bool(usar_semilla_default or fecha_semilla_dinamica is None),
            "metadatos": metadatos_extra or {},
        }

        payload_str = json.dumps(payload_contrato, ensure_ascii=False)
        codigo_bridge, token_hmac, ticks_sob, _, time_after_eli, tick_firma = self.emitir(payload_str)
        tash = f"{codigo_bridge}|TICK_FIRMA:{tick_firma}"

        return {
            "tash": tash,
            "token": token_hmac,
            "ticks_soberanos": ticks_sob,
            "tick_firma": tick_firma,
            "timestamp_eli": time_after_eli,
            "semilla_iso_gdl": semilla_gdl.isoformat(),
            "clave_temporal": clave_temporal_canónica,
            "payload": payload_contrato,
        }

    def abrir_contrato_aureo(
        self,
        tash: str,
        token: str,
        clave_usuario: Optional[str] = None,
        instante_lectura_gdl: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Evalúa la lectura del contrato áureo en el microsegundo exacto de apertura:
        - Si clave_usuario coincide exactamente con la clave temporal (fecha y hora semilla GDL):
          proyecta la permutación desde la semilla real hasta el microsegundo de apertura.
        - Si no se proporciona clave o es incorrecta:
          proyecta un Espejismo (permutación alternativa del microsegundo de apertura)
          junto con su número/identificador de permutación propio y reconstruible.
        """
        es_valido, msg_crypto, datos = self.verificar_y_descifrar(tash, token)
        if not es_valido or not datos:
            return {
                "ok": False,
                "error": msg_crypto,
            }

        m0_elementos = datos.get("M0", [])
        semilla_real_gdl = datetime.fromisoformat(datos["semilla_iso_gdl"]).astimezone(self.GDL_TZ)
        clave_real = datos.get("clave_temporal", self.formatear_clave_temporal(semilla_real_gdl))

        lectura_gdl = (
            instante_lectura_gdl.astimezone(self.GDL_TZ)
            if instante_lectura_gdl is not None
            else datetime.now(self.GDL_TZ)
        )
        ticks_lectura = self.beat.get_reloj_soberano()
        _, eli_lectura = self.beat.get_elitime_from_ticks(ticks_lectura)

        clave_ingresada = (clave_usuario or "").strip()
        conocimiento_verificado = bool(clave_ingresada) and hmac.compare_digest(clave_ingresada, clave_real)

        if conocimiento_verificado:
            delta_us = self._calcular_microsegundos_desde_semilla(semilla_real_gdl, lectura_gdl)
            fase_aplicada = f"SINCERIDAD|{clave_real}|{token[:16]}"
            id_perm = self._calcular_id_permutacion(delta_us, fase_aplicada)
            estado = "LECTURA_PROYECTADA"
        else:
            # Cada apertura sin clave (o con clave errónea) genera un espejismo único
            # en el microsegundo de lectura con su propio identificador reconstruible.
            entropia_apertura = f"{lectura_gdl.isoformat()}|{time.perf_counter_ns()}|{clave_ingresada}"
            desfase_espejismo_us = int(hashlib.sha256(entropia_apertura.encode("utf-8")).hexdigest()[:16], 16)
            fase_aplicada = "ESPEJISMO_PUBLICO"
            id_perm = self._calcular_id_permutacion(desfase_espejismo_us, fase_aplicada)
            estado = "ESPEJISMO"

        versos_proyectados = self.permutar_sustrato(m0_elementos, id_perm, fase_aplicada)

        return {
            "ok": True,
            "estado": estado,
            "id_permutacion": id_perm,
            "fase_reconstruccion": fase_aplicada,
            "instante_lectura_gdl": lectura_gdl.strftime("%Y-%m-%d %H:%M:%S.%f") + " (GDL UTC-6)",
            "timestamp_eli_lectura": eli_lectura,
            "ticks_lectura": ticks_lectura,
            "titulo": datos.get("Titulo", "Obra 1001"),
            "autor": datos.get("Autor", ""),
            "elementos_proyectados": versos_proyectados,
            "m0_base": m0_elementos,
        }
