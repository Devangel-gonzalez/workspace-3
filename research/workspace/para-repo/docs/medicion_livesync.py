"""
Arnés de medición VP-13 · True Level: Playblast
================================================
Mide la cadencia real del canal Live Sync para separar tres cuellos posibles:
  P-01  el socket se vacía a ~10 Hz (accept con timeout 0.1 s)
  P-05  inanición del hilo principal durante el scrub (hipótesis)
  P-04  coste del apply en el Cliente (fcurve.update + restore/re-key)

SOLO OBSERVACIÓN. No modifica el addon, no añade timers, no cambia ningún
comportamiento. Envuelve métodos en runtime y los restaura al parar.

USO
  1. Workspace Scripting > editor Text > Open > este archivo > Run Script.
     Hacerlo EN LOS DOS peers (Host y Cliente), con la sesión ya activa.
  2. F3 > "LSync marca" para etiquetar cada fase (scrub_lento, scrub_rapido, ...).
  3. F3 > "LSync parar" para volcar el informe. O volver a Run Script (toggle).
  4. Enviar los dos .jsonl que indica la consola.
     En Windows la salida se ve en Window > Toggle System Console.
"""

import json
import os
import sys
import threading
import time

import bpy

# El Text Editor de Blender ejecuta cada Run Script en un namespace NUEVO.
# El estado tiene que vivir en un sitio que sobreviva entre ejecuciones, o el
# segundo Run Script volvería a envolver en vez de parar (doble instrumentación).
_STATE = bpy.app.driver_namespace.setdefault("_lsync_measure", {"installed": False})

# Tabla de enganches: (clase, método, clave). La propiedad de cada método está
# verificada contra f00d655; no la deduzcas por el nombre.
HOOKS = [
    ("LiveSyncEngine",      "_tick",        None),          # tratado aparte
    ("LiveSyncEngine",      "_drain_inbox", "drain"),
    ("HostPoseStreamer",    "_update",      "update"),
    ("LiveSyncBroadcaster", "broadcast",    None),          # tratado aparte
    ("FrameDecoder",        "feed",         None),          # tratado aparte
    ("ClientPoseApplier",   "apply",        "apply"),
    ("ClientPoseApplier",   "_write_pose",  "write_pose"),
    ("ClientPoseApplier",   "_restore",     "restore"),
]


# --------------------------------------------------------------------------- #
# Localizar los módulos del addon sin depender del nombre del paquete
# --------------------------------------------------------------------------- #
def _find_modules():
    ls = hd = None
    fallback_ls = fallback_hd = None
    for name, mod in list(sys.modules.items()):
        if mod is None:
            continue
        has_ls = hasattr(mod, "LiveSyncEngine") and hasattr(mod, "HostPoseStreamer")
        has_hd = hasattr(mod, "update_client_frame")
        # Preferencia por el nombre real del módulo: evita engancharse a una
        # copia del namespace que casualmente expone los mismos atributos.
        if has_ls:
            if name == "live_sync" or name.endswith(".live_sync"):
                ls = mod
            elif fallback_ls is None:
                fallback_ls = mod
        if has_hd:
            if name == "handlers" or name.endswith(".handlers"):
                hd = mod
            elif fallback_hd is None:
                fallback_hd = mod
    return ls or fallback_ls, hd or fallback_hd


types_FunctionType = type(lambda: None)


def _closure_original(fn):
    """El original guardado en la clausura de un wrapper nuestro, o None."""
    for cell in (fn.__closure__ or ()):
        try:
            v = cell.cell_contents
        except ValueError:
            continue
        if isinstance(v, types_FunctionType):
            return v
    return None


def _recover_leftovers(ls, hd):
    """Deshace wrappers de un intento anterior que falló a medias.

    Un _install que lanza excepción deja los métodos ya envueltos sin estado
    registrado, así que el toggle no puede pararlos. Aquí se recuperan por la
    clausura del wrapper, sin necesidad de aquel estado.
    """
    undone = 0
    collectors = []
    for cls_name, attr, _key in HOOKS:
        cls = getattr(ls, cls_name, None)
        if cls is None:
            continue
        cur = cls.__dict__.get(attr)
        if isinstance(cur, types_FunctionType) and cur.__name__ == "inner":
            orig = _closure_original(cur)
            if orig is not None:
                setattr(cls, attr, orig)
                undone += 1
            for cell in (cur.__closure__ or ()):
                try:
                    v = cell.cell_contents
                except ValueError:
                    continue
                if hasattr(v, "fh") and hasattr(v, "rows"):
                    collectors.append(v)
    lst = bpy.app.handlers.frame_change_pre
    for i, fn in enumerate(lst):
        if getattr(fn, "__name__", "") == "wrapper" and getattr(fn, "__defaults__", None):
            orig = fn.__defaults__[0]
            if callable(orig):
                lst[i] = orig
                undone += 1
    for c in collectors:
        try:
            c.fh.close()
        except Exception:
            pass
    if undone:
        print(f"[LSync] Recuperados {undone} enganches de un intento anterior fallido.")
    return undone


# --------------------------------------------------------------------------- #
# Recolección por buckets de 1 segundo
# --------------------------------------------------------------------------- #
class Collector:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.t0 = time.perf_counter()
        self.t0_wall = time.time()
        self.bucket = None
        self.sec = None
        self.last_tick = None
        self.last_feed = None
        self.marks = []
        self.rows = []
        self.fh = open(path, "w", encoding="utf-8")

    def bump(self, key, value=1, mode="count"):
        now = time.perf_counter()
        sec = int(now - self.t0)
        with self.lock:
            if self.sec != sec:
                self._flush()
                self.sec = sec
                self.bucket = {"t": sec, "n": {}}
            n = self.bucket["n"]
            if mode == "count":
                n[key] = n.get(key, 0) + value
            elif mode == "max":
                n[key] = max(n.get(key, 0), value)
            elif mode == "sum":
                n[key] = n.get(key, 0.0) + value

    def gap(self, kind, now):
        attr = "last_" + kind
        prev = getattr(self, attr)
        setattr(self, attr, now)
        if prev is not None:
            self.bump(kind + "_gap_ms_max", (now - prev) * 1000.0, "max")

    def mark(self, label):
        with self.lock:
            self.marks.append({"t": round(time.perf_counter() - self.t0, 3), "label": label})
        print(f"[LSync] marca: {label}")

    def _flush(self):
        if self.bucket is None:
            return
        self.bucket["marks"] = [m["label"] for m in self.marks
                                if self.sec is not None and self.sec <= m["t"] < self.sec + 1]
        self.rows.append(self.bucket)
        self.fh.write(json.dumps(self.bucket, ensure_ascii=False) + "\n")
        self.fh.flush()
        self.bucket = None

    def close(self, role, module_name):
        with self.lock:
            self._flush()
            summary = {"kind": "summary", "role": role, "module": module_name,
                       "seconds": len(self.rows), "marks": self.marks,
                       "t0_wall": self.t0_wall,
                       "t0_iso": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.t0_wall)),
                       "blender": bpy.app.version_string}
            self.fh.write(json.dumps(summary, ensure_ascii=False) + "\n")
            self.fh.close()
        return summary


# --------------------------------------------------------------------------- #
# Instalación / restauración
# --------------------------------------------------------------------------- #
def _install():
    ls, hd = _find_modules()
    if ls is None:
        print("[LSync] NO se encontró el módulo live_sync. ¿Sesión activa y addon cargado?")
        return False

    _recover_leftovers(ls, hd)

    try:
        role = "host" if ls.is_host() else "client"
    except Exception:
        role = "unknown"

    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(os.path.expanduser("~"), f"lsync_medicion_{role}_{stamp}.jsonl")
    n = 2
    while os.path.exists(path):
        path = os.path.join(os.path.expanduser("~"),
                            f"lsync_medicion_{role}_{stamp}_{n}.jsonl")
        n += 1

    col = Collector(path)
    originals = []          # (obj, attr, valor_original)
    handler_slot = []       # (lista, indice, funcion_original)
    missing = []

    def wrap(obj, attr, make):
        orig = getattr(obj, attr, None)
        if orig is None:
            missing.append(f"{obj.__name__}.{attr}")
            return False
        originals.append((obj, attr, orig))
        setattr(obj, attr, make(orig))
        return True

    def timed(obj, attr, key):
        def make(orig):
            def inner(*a, **kw):
                t = time.perf_counter()
                try:
                    return orig(*a, **kw)
                finally:
                    col.bump(key + "_ms", (time.perf_counter() - t) * 1000.0, "sum")
                    col.bump(key + "_calls")
            return inner
        return wrap(obj, attr, make)

    try:
        # --- tick del motor: la cadencia real del hilo principal --------- #
        def make_tick(orig):
            def inner(self, *a, **kw):
                now = time.perf_counter()
                col.gap("tick", now)
                col.bump("ticks")
                try:
                    return orig(self, *a, **kw)
                finally:
                    col.bump("tick_ms", (time.perf_counter() - now) * 1000.0, "sum")
            return inner
        wrap(ls.LiveSyncEngine, "_tick", make_tick)

        # --- Host: producción y profundidad de la cola ------------------ #
        def make_broadcast(orig):
            def inner(self, payload):
                r = orig(self, payload)
                col.bump("broadcasts")
                col.bump("outbound_max", len(self._outbound), "max")
                return r
            return inner
        wrap(ls.LiveSyncBroadcaster, "broadcast", make_broadcast)

        # --- Cliente: llegadas por el socket (hilo lector) -------------- #
        def make_feed(orig):
            def inner(self, data):
                out = orig(self, data)
                now = time.perf_counter()
                if out:
                    col.gap("feed", now)
                    col.bump("arrivals", len(out))
                    col.bump("arrival_burst_max", len(out), "max")
                return out
            return inner
        wrap(ls.FrameDecoder, "feed", make_feed)

        # --- resto de la tabla, cronometrados --------------------------- #
        for cls_name, attr, key in HOOKS:
            if key is None:
                continue
            cls = getattr(ls, cls_name, None)
            if cls is None:
                missing.append(cls_name)
                continue
            timed(cls, attr, key)

        # --- push de metadato por cada cambio de frame ------------------ #
        if hd is not None:
            lst = bpy.app.handlers.frame_change_pre
            for i, fn in enumerate(lst):
                if getattr(fn, "__name__", "") == "update_client_frame":
                    orig = fn

                    def wrapper(scene, _orig=orig):
                        t = time.perf_counter()
                        try:
                            return _orig(scene)
                        finally:
                            col.bump("frame_changes")
                            col.bump("metadata_ms", (time.perf_counter() - t) * 1000.0, "sum")

                    bpy.app.handlers.persistent(wrapper)
                    lst[i] = wrapper
                    handler_slot.append((lst, i, orig))
                    break
    except Exception as exc:
        # Instalación atómica: si algo falla, no queda nada envuelto.
        for obj, attr, orig in reversed(originals):
            setattr(obj, attr, orig)
        for lst, i, orig in handler_slot:
            lst[i] = orig
        try:
            col.fh.close()
        except Exception:
            pass
        print(f"[LSync] FALLO al instalar: {exc!r}. Todo restaurado, no queda nada instrumentado.")
        raise

    _STATE.update(installed=True, col=col, originals=originals,
                  handler_slot=handler_slot, ls=ls, role=role, path=path)

    print("=" * 68)
    print(f"[LSync] Midiendo como {role.upper()}  ·  Blender {bpy.app.version_string}")
    print(f"[LSync] Informe: {path}")
    if missing:
        print(f"[LSync] AVISO: no existían y se omitieron: {', '.join(missing)}")
    print("[LSync] F3 > 'LSync marca' para etiquetar fases; 'LSync parar' para terminar.")
    print("=" * 68)
    return True


def _uninstall():
    for obj, attr, orig in reversed(_STATE["originals"]):
        setattr(obj, attr, orig)
    for lst, i, orig in _STATE["handler_slot"]:
        if i < len(lst) and getattr(lst[i], "__name__", "") == "wrapper":
            lst[i] = orig
    col = _STATE["col"]
    summary = col.close(_STATE["role"], _STATE["ls"].__name__)

    print("=" * 68)
    print(f"[LSync] PARADO · {summary['seconds']} segundos con actividad · inicio {summary['t0_iso']}")
    print(f"[LSync] Archivo: {_STATE['path']}")
    keys = ["ticks", "tick_gap_ms_max", "broadcasts", "outbound_max", "frame_changes",
            "metadata_ms", "arrivals", "arrival_burst_max", "feed_gap_ms_max",
            "drain_calls", "apply_calls", "write_pose_ms", "restore_ms"]
    print("[LSync] t | " + " | ".join(k.replace("_gap_ms_max", "Gap") for k in keys))
    for r in col.rows:
        n = r["n"]
        cells = []
        for k in keys:
            v = n.get(k)
            cells.append("-" if v is None else (f"{v:.0f}" if isinstance(v, float) else str(v)))
        tag = ("  <" + ",".join(r["marks"]) + ">") if r.get("marks") else ""
        print(f"[LSync] {r['t']:>3} | " + " | ".join(cells) + tag)
    print("=" * 68)

    # Desregistrar por nombre de tipo RNA, no por la clase local: tras un
    # segundo Run Script las clases locales son otras y no están registradas.
    for rna in ("WM_OT_lsync_measure_mark", "WM_OT_lsync_measure_stop"):
        cls = getattr(bpy.types, rna, None)
        if cls is not None:
            try:
                bpy.utils.unregister_class(cls)
            except RuntimeError:
                pass
    _STATE.clear()
    _STATE["installed"] = False


# --------------------------------------------------------------------------- #
# Operadores de control
# --------------------------------------------------------------------------- #
FASES = [
    ("reposo", "0 · reposo", "10 s sin tocar nada, hueso seleccionado"),
    ("drag_hueso", "1 · drag_hueso", "10 s rotando el hueso continuamente"),
    ("scrub_lento", "2 · scrub_lento", "15 s moviendo el playhead despacio"),
    ("scrub_medio", "3 · scrub_medio", "15 s a la velocidad en que ya notas retraso"),
    ("scrub_rapido", "4 · scrub_rapido", "15 s lo mas rapido posible, hasta ver que se congela"),
    ("reposo_final", "5 · reposo_final", "5 s soltando y esperando la recuperacion"),
    ("scrub_rapido_loop", "6 · scrub_rapido_loop", "15 s igual que la 4, con el Cliente en bucle"),
    ("otra", "otra (texto libre)", "Etiqueta personalizada"),
]


class LSYNC_OT_mark(bpy.types.Operator):
    bl_idname = "wm.lsync_measure_mark"
    bl_label = "LSync marca"
    bl_description = "Marca el inicio de una fase de la medición VP-13"
    bl_options = {"REGISTER"}

    fase: bpy.props.EnumProperty(name="Fase", items=FASES, default="reposo")
    texto: bpy.props.StringProperty(name="Texto", default="")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=320)

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "fase")
        if self.fase == "otra":
            col.prop(self, "texto")

    def execute(self, context):
        if not _STATE.get("installed"):
            self.report({"WARNING"}, "La medición no está arrancada: Run Script primero")
            return {"CANCELLED"}
        label = (self.texto.strip() or "sin_nombre") if self.fase == "otra" else self.fase
        _STATE["col"].mark(label)
        self.report({"INFO"}, f"Marca: {label}")
        return {"FINISHED"}


class LSYNC_OT_stop(bpy.types.Operator):
    bl_idname = "wm.lsync_measure_stop"
    bl_label = "LSync parar"
    bl_description = "Detiene la medición, restaura los métodos y vuelca el informe"

    def execute(self, context):
        if _STATE.get("installed"):
            _uninstall()
        return {"FINISHED"}


if _STATE.get("installed"):
    print("[LSync] Ya estaba midiendo: parando y restaurando.")
    _uninstall()
else:
    if _install():
        for cls in (LSYNC_OT_mark, LSYNC_OT_stop):
            if getattr(bpy.types, "WM_OT_" + cls.bl_idname.split(".")[1], None) is None:
                try:
                    bpy.utils.register_class(cls)
                except RuntimeError:
                    pass
