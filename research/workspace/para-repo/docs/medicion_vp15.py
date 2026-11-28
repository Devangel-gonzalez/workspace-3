"""
Arnés de medición VP-15 · True Level: Playblast
===============================================
Responde a una sola pregunta: **¿cuánto cuesta asignar el tipo de keyframe en la
inserción del temporal del Cliente, usando options={"FAST"}?**  (D-51)

Contexto: P-04 ya registra que el `fcurve.update()` incondicional rehace
ordenamiento y handles, anulando parte del ahorro de FAST. VP-13 midió ese coste
con UN SOLO hueso. Esto mide la línea del tipo, aislada, en el régimen de scrub.

QUÉ HACE
  1. SONDA previa sobre datos desechables:
       · ¿`insert()` acepta el kwarg `type=` en esta versión de Blender?
       · ¿asignar `.type` altera los handles o la interpolación de los vecinos?
     Crea un objeto temporal, lo anima, compara y lo borra. No toca tu escena.
  2. A/B EN RUNTIME sobre `ClientPoseApplier._set_keyframe`, alternando bloques:
       modo A  reimplementación fiel SIN la línea del tipo  (línea base)
       modo B  igual + `kf.type = 'BREAKDOWN'` antes del update
       modo C  igual + `type=` pasado al insert (solo si la sonda lo permite)
     Los tres son reimplementaciones idénticas salvo esa línea, así que la
     diferencia medida es SOLO esa línea. Sin búsquedas extra: `_find_point` es
     un escaneo lineal y añadir uno sesgaría el resultado.

SOLO OBSERVACIÓN del addon: no edita ningún archivo fuente. Envuelve un método en
runtime y lo restaura al parar. Efecto visible durante la medición: el temporal
alternará entre azul y el color por defecto. Es esperado.

USO
  1. Sesión activa, en el CLIENTE. Scripting > Text > Open > este archivo > Run.
  2. Haz scrub como en VP-13: lento, medio, rápido. Al menos 30 s de cada uno.
     Los modos alternan solos cada 6 s; no tienes que hacer nada.
  3. F3 > "VP15 parar" (o Run Script otra vez) para volcar el informe.
  4. Envía el .jsonl que indica la consola y copia el resumen de la consola.
     En Windows la consola se ve en Window > Toggle System Console.
"""

import inspect
import json
import os
import sys
import time

import bpy

_STATE = bpy.app.driver_namespace.setdefault("_vp15", {"installed": False})
BLOCK_S = 6.0          # duración de cada bloque de modo
TYPE = "BREAKDOWN"

# LA SONDA CREA UN OBJETO TEMPORAL. Con la sesión activa, el Cliente TODAVÍA
# publica por rutas sin cerrar (DD-02, fase 1 sin aplicar), así que ese objeto
# podría viajar al Host y contaminar su escena. Por eso va desactivada.
#
# Para ejecutarla: SIN sesión conectada, pon RUN_PROBE = True y Run Script.
# Responde en dos segundos si el kwarg `type=` existe y si el tipo altera los
# handles vecinos. Luego vuelve a False para la medición A/B con sesión.
RUN_PROBE = False


# --------------------------------------------------------------------------- #
# Localizar el módulo del addon sin depender del nombre del paquete
# --------------------------------------------------------------------------- #
def _find_live_sync():
    best = None
    for name, mod in list(sys.modules.items()):
        if mod is None:
            continue
        if hasattr(mod, "ClientPoseApplier") and hasattr(mod, "_find_point"):
            if name == "live_sync" or name.endswith(".live_sync"):
                return mod
            if best is None:
                best = mod
    return best


def _session_active():
    """True si hay sesión activa. Conservador: ante la duda, True."""
    for name, mod in list(sys.modules.items()):
        if mod is None or not name.endswith(".interface"):
            continue
        sess = getattr(mod, "session", None)
        if sess is None:
            continue
        state = getattr(sess, "state", None)
        if state is None:
            return True
        return str(state) == "STATE_ACTIVE" or getattr(state, "name", "") == "ACTIVE"
    try:
        wm = bpy.context.window_manager
        s = getattr(wm, "session", None)
        if s is not None and getattr(s, "is_host", False):
            return True
    except Exception:
        pass
    return True


# --------------------------------------------------------------------------- #
# SONDA 1 y 2 · datos desechables, se borran siempre
# --------------------------------------------------------------------------- #
def probe():
    res = {"kwarg_type": False, "kwarg_error": None,
           "handles_changed": None, "smoothing_modes": {}}
    obj = None
    act = None
    try:
        bpy.ops.mesh.primitive_cube_add()
        obj = bpy.context.active_object
        obj.name = "_vp15_probe_tmp"
        for f, v in ((1, 0.0), (10, 1.0), (20, 0.5), (30, 2.0), (40, 0.0)):
            obj.location.x = v
            obj.keyframe_insert(data_path="location", index=0, frame=f)
        act = obj.animation_data.action
        fc = None
        for c in act.fcurves:
            if c.data_path == "location" and c.array_index == 0:
                fc = c
                break
        if fc is None or len(fc.keyframe_points) < 5:
            res["handles_changed"] = "sonda sin curva utilizable"
            return res

        # --- ¿el kwarg existe? se prueba en un frame desechable ---------------
        try:
            k = fc.keyframe_points.insert(99, 0.0, options={"FAST"}, type=TYPE)
            res["kwarg_type"] = (getattr(k, "type", None) == TYPE)
            fc.keyframe_points.remove(k)
        except TypeError as e:
            res["kwarg_error"] = str(e)
        except Exception as e:
            res["kwarg_error"] = repr(e)

        # --- ¿el tipo altera los vecinos? ------------------------------------
        def snapshot():
            return [(tuple(p.handle_left), tuple(p.handle_right),
                     p.handle_left_type, p.handle_right_type, p.interpolation)
                    for p in fc.keyframe_points]

        modes = ["NONE", "CONT_ACCEL"]
        has_smoothing = hasattr(fc, "auto_handle_smoothing")
        for mode in (modes if has_smoothing else [None]):
            try:
                if has_smoothing:
                    fc.auto_handle_smoothing = mode
                for p in fc.keyframe_points:
                    p.handle_left_type = "AUTO_CLAMPED"
                    p.handle_right_type = "AUTO_CLAMPED"
                    p.type = "KEYFRAME"
                fc.update()
                before = snapshot()
                mid = fc.keyframe_points[2]
                mid.type = TYPE
                fc.update()
                after = snapshot()
                diff = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
                # el propio punto central puede cambiar de tipo: se excluye
                diff = [i for i in diff if i != 2]
                res["smoothing_modes"][str(mode)] = {
                    "vecinos_alterados": diff,
                    "identico": not diff,
                }
            except Exception as e:
                res["smoothing_modes"][str(mode)] = {"error": repr(e)}
        res["handles_changed"] = any(
            not v.get("identico", False) for v in res["smoothing_modes"].values()
        )
    except Exception as e:
        res["error"] = repr(e)
    finally:
        try:
            if obj is not None:
                bpy.data.objects.remove(obj, do_unlink=True)
            if act is not None and act.users == 0:
                bpy.data.actions.remove(act)
        except Exception:
            pass
    return res


# --------------------------------------------------------------------------- #
# Recolección
# --------------------------------------------------------------------------- #
class Rec:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w", encoding="utf-8")
        self.rows = []
        self.t0 = time.perf_counter()

    def emit(self, **kw):
        kw["t"] = round(time.perf_counter() - self.t0, 4)
        self.fh.write(json.dumps(kw, ensure_ascii=False) + "\n")
        self.rows.append(kw)
        if len(self.rows) % 250 == 0:
            try:
                self.fh.flush()
            except Exception:
                pass

    def close(self):
        try:
            self.fh.flush()
            self.fh.close()
        except Exception:
            pass


def _pct(vals, q):
    if not vals:
        return 0.0
    s = sorted(vals)
    return s[min(len(s) - 1, int(q * len(s)))]


def summarize(rec, probe_res):
    print("\n" + "=" * 68)
    print("VP-15 · resumen")
    print("=" * 68)
    print("SONDA · kwarg type= en insert():",
          "SOPORTADO" if probe_res.get("kwarg_type") else
          "NO soportado (%s)" % probe_res.get("kwarg_error"))
    for m, v in probe_res.get("smoothing_modes", {}).items():
        print("SONDA · auto_handle_smoothing=%s → vecinos alterados: %s"
              % (m, v.get("vecinos_alterados", v.get("error"))))
    print("-" * 68)
    print("%-6s %-8s %8s %10s %10s %10s" %
          ("modo", "rama", "n", "mediana us", "p95 us", "max us"))
    groups = {}
    for r in rec.rows:
        if r.get("ev") != "call":
            continue
        groups.setdefault((r["mode"], r["branch"]), []).append(r["us"])
    for (mode, branch), vals in sorted(groups.items()):
        print("%-6s %-8s %8d %10.1f %10.1f %10.1f" %
              (mode, branch, len(vals), _pct(vals, .5), _pct(vals, .95), max(vals)))
    print("-" * 68)
    for branch in ("insert", "fast"):
        a = groups.get(("A", branch), [])
        for other in ("B", "C"):
            b = groups.get((other, branch), [])
            if a and b:
                d = _pct(b, .5) - _pct(a, .5)
                print("rama %-7s  %s - A = %+.1f us en la mediana  (%+.1f %%)"
                      % (branch, other, d, 100.0 * d / max(_pct(a, .5), 1e-9)))
    # --- estratificación por nkeys: A y B pueden pisar poblaciones distintas ---
    print("-" * 68)
    print("B - A estratificado por nkeys (mediana us; solo estratos con n>=15 en ambos)")
    for branch in ("insert", "fast"):
        strata = {}
        for r in rec.rows:
            if r.get("ev") == "call" and r["branch"] == branch:
                strata.setdefault(r["nkeys"], {}).setdefault(r["mode"], []).append(r["us"])
        num = den = 0.0
        for nk in sorted(strata):
            a = strata[nk].get("A", [])
            b = strata[nk].get("B", [])
            if len(a) >= 15 and len(b) >= 15:
                ma, mb = _pct(a, .5), _pct(b, .5)
                w = min(len(a), len(b))
                num += (mb - ma) * w
                den += w
                print("  %-6s nkeys=%3d  A n=%4d %6.1f | B n=%4d %6.1f | %+6.2f us"
                      % (branch, nk, len(a), ma, len(b), mb, mb - ma))
        if den:
            print("  >>> %-6s delta ponderado: %+.2f us" % (branch, num / den))
    print("  NOTA: la rama fast es idéntica en A y B (no asigna tipo).")
    print("        Sirve de CONTROL NEGATIVO: su delta es el suelo de ruido.")
    print("=" * 68)
    print("Archivo:", rec.path)
    print("Envía ese .jsonl junto con este resumen.")


# --------------------------------------------------------------------------- #
# Instalación / desinstalación
# --------------------------------------------------------------------------- #
def _original_static(cls, attr):
    cur = cls.__dict__.get(attr)
    if isinstance(cur, staticmethod):
        return cur.__func__
    return cur


def install():
    ls = _find_live_sync()
    if ls is None:
        print("[VP15] No encuentro el módulo live_sync. ¿Addon activo y sesión iniciada?")
        return
    cls = ls.ClientPoseApplier
    orig = _original_static(cls, "_set_keyframe")
    if orig is None or not callable(orig):
        print("[VP15] No encuentro ClientPoseApplier._set_keyframe.")
        return

    # Guarda: la reimplementación debe ser fiel al código congelado.
    try:
        src = inspect.getsource(orig)
    except Exception:
        src = ""
    for token in ('_find_point', 'options={"FAST"}', 'handle_left.y', 'fcurve.update()'):
        if token not in src:
            print("[VP15] ABORTADO: el código de _set_keyframe no coincide con lo esperado.")
            print("        Falta el token %r. No se instrumenta a ciegas." % token)
            return

    if RUN_PROBE:
        if _session_active():
            print("[VP15] SONDA OMITIDA: hay sesión activa. La sonda crea un objeto "
                  "temporal y el Cliente aún publica por rutas sin cerrar (DD-02). "
                  "Ejecútala sin sesión conectada.")
            pr = {"kwarg_type": False, "kwarg_error": "sonda omitida: sesion activa",
                  "handles_changed": None, "smoothing_modes": {}}
        else:
            pr = probe()
    else:
        pr = {"kwarg_type": False, "kwarg_error": "sonda no ejecutada (RUN_PROBE=False)",
              "handles_changed": None, "smoothing_modes": {}}
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(os.path.expanduser("~"), "vp15_cliente_%s.jsonl" % stamp)
    rec = Rec(path)
    rec.emit(ev="meta", blender=bpy.app.version_string,
             block_s=BLOCK_S, modes=modes, run_probe=RUN_PROBE)
    rec.emit(ev="probe", **pr)
    print("[VP15] Sonda:", json.dumps(pr, ensure_ascii=False))

    find_point = ls._find_point
    allow_c = bool(pr.get("kwarg_type"))
    modes = ["A", "B", "C"] if allow_c else ["A", "B"]
    state = {"t_block": time.perf_counter(), "i": 0}

    def inner(fcurve, frame, value):
        now = time.perf_counter()
        if now - state["t_block"] >= BLOCK_S:
            state["t_block"] = now
            state["i"] = (state["i"] + 1) % len(modes)
        mode = modes[state["i"]]

        t0 = time.perf_counter_ns()
        point = find_point(fcurve, frame)
        n = len(fcurve.keyframe_points)
        if point is not None:
            branch = "fast"
            point.co.y = value
            point.handle_left.y = value
            point.handle_right.y = value
            fcurve.update()
        else:
            branch = "insert"
            if mode == "C":
                fcurve.keyframe_points.insert(frame, value,
                                              options={"FAST"}, type=TYPE)
            else:
                kf = fcurve.keyframe_points.insert(frame, value, options={"FAST"})
                if mode == "B":
                    kf.type = TYPE
            fcurve.update()
        us = (time.perf_counter_ns() - t0) / 1000.0
        rec.emit(ev="call", mode=mode, branch=branch, us=round(us, 2), nkeys=n)

    cls._set_keyframe = staticmethod(inner)
    _STATE.update(installed=True, cls=cls, orig=orig, rec=rec, probe=pr)
    print("[VP15] Instrumentado. Modos %s alternando cada %.0f s." % (modes, BLOCK_S))
    print("[VP15] Haz scrub en el HOST. Luego F3 > 'VP15 parar' en este Cliente.")


def stop():
    cls = _STATE.get("cls")
    orig = _STATE.get("orig")
    rec = _STATE.get("rec")
    if cls is not None and orig is not None:
        cls._set_keyframe = staticmethod(orig)
    try:
        if rec is not None:
            try:
                summarize(rec, _STATE.get("probe", {}))
            except Exception as exc:
                print("[VP15] El resumen falló (%s), pero los datos están a salvo." % exc)
                if rec is not None:
                    print("[VP15] Archivo:", getattr(rec, "path", "?"))
    finally:
        if rec is not None:
            rec.close()
        _STATE.clear()
        _STATE["installed"] = False
    print("[VP15] Parado y método original restaurado.")


class VP15Stop(bpy.types.Operator):
    bl_idname = "wm.vp15_stop"
    bl_label = "VP15 parar"

    def execute(self, context):
        stop()
        return {"FINISHED"}


def register():
    try:
        bpy.utils.register_class(VP15Stop)
    except Exception:
        pass


def unregister():
    try:
        bpy.utils.unregister_class(VP15Stop)
    except Exception:
        pass


if _STATE.get("installed"):
    stop()
    unregister()
else:
    register()
    install()
