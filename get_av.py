import numpy as np

archivos = ['sigma_1TAp.dat', 'sigma_1TApp.dat', 'sigma_2TApp.dat', 'sigma_1SAp.dat', "PM_D2_22e6ev.txt"]

# ===== Parám. de comparación =====
THR_E = 1.09   # eV: solo comparamos puntos con E_exp >= THR_E

# --- carga ---
dat1TAp  = np.loadtxt(archivos[0])
dat1TApp = np.loadtxt(archivos[1])
dat2TApp = np.loadtxt(archivos[2])
dat1SAp  = np.loadtxt(archivos[3])
expdat   = np.loadtxt(archivos[4], skiprows=1)   # [E_exp, sigma_exp]

# --- promedio tripletes (tu ponderación) ---
energia = dat1TApp[:, 0]
aver    = np.zeros_like(energia)
for i in range(len(energia)):
    if dat1TAp[i,0] <= 4.0 and dat1TApp[i,0] <= 4.0 and dat2TApp[i,0] <= 4.0:
        aver[i] = (dat1TAp[i,1]*0.3331061327556313
                + dat1TApp[i,1]*0.3331061327556313
                + dat2TApp[i,1]*0.33375675259177817)

# --- prepara arrays ---
E_th   = np.asarray(energia, float)
sig_th = np.asarray(aver,    float)
E_exp  = np.asarray(expdat[:,0], float)
sig_exp= np.asarray(expdat[:,1], float)

# Solo puntos experimentales dentro del rango teórico
in_range    = (E_exp >= E_th.min()) & (E_exp <= E_th.max())
E_exp_in    = E_exp[in_range]
sig_exp_in  = sig_exp[in_range]

# Interpola teoría en energías experimentales (en el rango)
sig_th_on_exp = np.interp(E_exp_in, E_th, sig_th)

# ===== NUEVO: filtro por energía =====
mask_E = E_exp_in >= THR_E
E_exp_f     = E_exp_in[mask_E]
sig_exp_f   = sig_exp_in[mask_E]
sig_th_f    = sig_th_on_exp[mask_E]

# --- métricas por punto (filtradas por energía) ---
eps = 1e-12
abs_diff   = np.abs(sig_th_f - sig_exp_f)

# SMAPE con 100× (rango 0–100 %)
smape = 100.0 * abs_diff / (np.abs(sig_th_f) + np.abs(sig_exp_f) + eps)

# MAPE solo donde sigma_exp_f > 0 (si no, NaN)
mask_mape  = np.abs(sig_exp_f) > eps
mape_all   = np.full_like(E_exp_f, np.nan, dtype=float)
mape_all[mask_mape] = 100.0 * abs_diff[mask_mape] / np.abs(sig_exp_f[mask_mape])

def resumen(x):
    x = np.asarray(x)[np.isfinite(x)]
    return dict(
        N=int(x.size),
        mean_pct=float(np.mean(x)) if x.size else np.nan,
        median_pct=float(np.median(x)) if x.size else np.nan,
        p90_pct=float(np.percentile(x, 90)) if x.size else np.nan,
        max_pct=float(np.max(x)) if x.size else np.nan
    )

summary_mape  = resumen(mape_all)
summary_smape = resumen(smape)

# --- guarda tabla filtrada a fichero ---
out_table = f"diff_tripletes_vs_exp_Ege_{THR_E:.2f}.dat"
header = (
    "E_exp_eV  sigma_exp  sigma_th_interp  abs_diff  MAPE_percent  SMAPE_percent\n"
    f"# Filtro: E_exp >= {THR_E} eV\n"
    "# Nota: MAPE es NaN cuando sigma_exp≈0; SMAPE (0–100%) es robusto.\n"
)

data_cols = np.column_stack([E_exp_f, sig_exp_f, sig_th_f, abs_diff, mape_all, smape])
np.savetxt(out_table, data_cols, header=header, comments="", fmt="%.10g")
print(f"[OK] Tabla (filtrada por energía) guardada en: {out_table}")

# --- añade resumen al final ---
with open(out_table, "a") as f:
    f.write("\n# === Resumen (E_exp >= THR_E) ===\n")
    f.write(f"# MAPE : {summary_mape}\n")
    f.write(f"# SMAPE: {summary_smape}\n")

# (opcional) también por pantalla
print("\n=== Resumen (E_exp >= THR_E) ===")
print("MAPE :", summary_mape)
print("SMAPE:", summary_smape)

