import json
import glob
import os
from typing import Any, Set


def get_key_paths(obj: Any, prefix: str = "") -> Set[str]:
   
    paths = set()

    if isinstance(obj, dict):
        for k, v in obj.items():
            # armamos el path para la clave actual
            new_prefix = f"{prefix}.{k}" if prefix else k
            paths.add(new_prefix)

            # si el valor es otro dict, seguimos recursivamente
            if isinstance(v, dict):
                paths |= get_key_paths(v, new_prefix)

            # si el valor es una lista de dicts, usamos el primer elemento como referencia
            elif isinstance(v, list) and v and isinstance(v[0], dict):
                paths |= get_key_paths(v[0], new_prefix + "[]")

    return paths


def main():
    # === CONFIGURACIÓN ===
    # Archivo de plantilla (el JSON que define la estructura correcta)
    ruta_plantilla = "plantilla.json"

    # Carpeta donde están todos los JSON a validar
    carpeta_datos = "data"   # cámbialo si tu carpeta se llama distinto

    # Patrón de búsqueda de archivos JSON
    patron_archivos = os.path.join(carpeta_datos, "*.json")

    # === CARGAR PLANTILLA ===
    if not os.path.exists(ruta_plantilla):
        print(f"❌ No se encontró el archivo de plantilla: {ruta_plantilla}")
        return

    with open(ruta_plantilla, "r", encoding="utf-8") as f:
        json_ref = json.load(f)

    estructura_ref = get_key_paths(json_ref)
    print("📌 Estructura de referencia cargada desde:", ruta_plantilla)
    # Si quieres ver las keys, puedes descomentar esta línea:
    # print("\n".join(sorted(estructura_ref)))

    # === BUSCAR ARCHIVOS A VALIDAR ===
    archivos = glob.glob(patron_archivos)

    if not archivos:
        print(f"⚠️ No se encontraron archivos JSON en la carpeta: {carpeta_datos}")
        return

    print(f"🔎 Validando {len(archivos)} archivo(s) JSON en la carpeta '{carpeta_datos}'...\n")

    todos_ok = True

    for ruta in archivos:
        with open(ruta, "r", encoding="utf-8") as f:
            try:
                obj = json.load(f)
            except json.JSONDecodeError as e:
                todos_ok = False
                print(f"❌ Error al leer '{os.path.basename(ruta)}': JSON inválido")
                print(f"   Detalle: {e}\n")
                continue

        estructura_actual = get_key_paths(obj)

        if estructura_actual != estructura_ref:
            todos_ok = False
            print(f"⚠️ Archivo: {os.path.basename(ruta)}")
            sobrantes = estructura_actual - estructura_ref
            faltantes = estructura_ref - estructura_actual

            if sobrantes:
                print("   Keys que SOBRAN (no están en la plantilla):")
                for k in sorted(sobrantes):
                    print("    -", k)

            if faltantes:
                print("   Keys que FALTAN (sí están en la plantilla):")
                for k in sorted(faltantes):
                    print("    -", k)

            print()  # línea en blanco
        else:
            print(f"✅ {os.path.basename(ruta)} -> estructura OK")

    print("\n==============================")
    if todos_ok:
        print("🎉 Resultado final: TODOS los JSON tienen la MISMA estructura que la plantilla.")
    else:
        print("🧾 Resultado final: HAY JSON con estructura distinta a la plantilla.")
        print("   Revisa los mensajes de arriba para ver detalles.")


if __name__ == "__main__":
    main()
