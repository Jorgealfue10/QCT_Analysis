#!/usr/bin/env python3
"""Sección eficaz de D2 promediada sobre la población rotacional inicial.

Ejecutar desde el directorio que contiene J0, ..., J6:
    python sigma_Boltzmann_D2.py --temperatura 300
    python sigma_Boltzmann_D2.py --temperatura 300 --jmax-particion 6
    python sigma_Boltzmann_D2.py --todas

Se conserva la distribución de la figura del usuario: rotor rígido y peso 2J+1.
"""
import argparse
from pathlib import Path

import numpy as np


Be_D2 = 0.0037912 * 8065.54429  # cm^-1
k_B = 0.69503476                # cm^-1/K
J_DATOS = range(7)


def get_BoltzDis(J, Be, T):
    return (2 * J + 1) * np.exp(-Be * J * (J + 1) / (k_B * T))


def leer_secciones(base):
    """Devuelve E y una matriz (n_energias, 7) con CA+B más AB+C."""
    energias = None
    secciones = []
    for J in J_DATOS:
        archivo = base / f"J{J}" / "sigma_by_channel.dat"
        datos = np.loadtxt(archivo, comments="#", usecols=(0, 1, 2), ndmin=2)
        if datos.size == 0 or not np.isfinite(datos).all():
            raise ValueError(f"{archivo}: datos vacíos o no finitos.")

        datos = datos[np.argsort(datos[:, 0])]
        energia = datos[:, 0]
        if np.any(np.diff(energia) == 0):
            raise ValueError(f"{archivo}: hay energías repetidas.")
        if energias is None:
            energias = energia
        elif energia.shape != energias.shape or not np.allclose(
            energia, energias, rtol=0, atol=1e-10
        ):
            raise ValueError(f"{archivo}: la malla de energía difiere de J0.")

        secciones.append(datos[:, 1] + datos[:, 2])

    return energias, np.column_stack(secciones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path("."),
                        help="Directorio con las carpetas J0 a J6 (por defecto, el actual).")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--temperatura", "-T", type=float, default=300.0, help="Temperatura rotacional en K.")
    grupo.add_argument("--todas", action="store_true", help="Calcula de 1 a 501 K en pasos de 1 K.")
    parser.add_argument("--jmax-particion", type=int, default=10,
                        help="Máximo J del denominador (10 como en la figura, 6 para solo los disponibles).")
    args = parser.parse_args()
    if args.jmax_particion < max(J_DATOS):
        parser.error("--jmax-particion debe ser al menos 6.")
    if not np.isfinite(args.temperatura) or args.temperatura <= 0:
        parser.error("--temperatura debe ser finita y positiva.")

    energias, sigma_J = leer_secciones(args.base)
    temperaturas = range(1, 502) if args.todas else [args.temperatura]
    niveles = np.arange(args.jmax_particion + 1)
    etiqueta = "1-501K" if args.todas else f"{args.temperatura}K".replace(".0K", "K")
    salida = args.base / f"sigma_Boltzmann_D2_{etiqueta}_Jpart{args.jmax_particion}.dat"

    columnas_J = " ".join(f"p{J}_sigma{J}" for J in J_DATOS)
    with salida.open("w", encoding="utf-8") as f:
        f.write(f"# D2: CA+B + AB+C; J_datos=0..6; J_particion=0..{args.jmax_particion}\n")
        f.write(f"# Be_cm-1={Be_D2:.10f}  kB_cm-1_K-1={k_B}  gJ=2J+1\n")
        prefijo = "T_K " if args.todas else ""
        f.write(f"# {prefijo}Ecol_eV sigma_Boltzmann {columnas_J}\n")
        for T in temperaturas:
            pesos = get_BoltzDis(niveles, Be_D2, T)
            poblaciones = pesos[:len(J_DATOS)] / pesos.sum()
            contribuciones = sigma_J * poblaciones
            sigma_total = contribuciones.sum(axis=1)
            tabla = np.column_stack((energias, sigma_total, contribuciones))
            if args.todas:
                tabla = np.column_stack((np.full(energias.size, T), tabla))

            texto_pesos = " ".join(f"{p:.10e}" for p in poblaciones)
            f.write(f"# T_K={T:g}  p(J0..J6)={texto_pesos}  suma={poblaciones.sum():.10f}\n")
            np.savetxt(f, tabla, fmt="%.10e")

    print(salida)


if __name__ == "__main__":
    main()
