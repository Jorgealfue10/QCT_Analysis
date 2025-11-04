import numpy as np

archivos = ['sigma_1TAp.dat', 'sigma_1TApp.dat', 'sigma_2TApp.dat', 'sigma_1SAp.dat', "PM_D2_22e6ev.txt"]

# ===== Parámetros =====
THR_E = 1.5          # eV; pon 1.5 si quieres el corte que sugiere Alex
EPS   = 1e-12         # umbral para evitar divisiones por ~0 al formar cocientes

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

E_th   = np.asarray(energia, float)
sig_th = np.asarray(aver,    float)

# --- datos experimentales ---
E_exp   = np.asarray(expdat[:,0], float)
sig_exp = np.asarray(expdat[:,1], float)

# --- restringe al rango teórico y al umbral de energía ---
in_range = (E_exp >= E_th.min()) & (E_exp <= E_th.max()) & (E_exp >= THR_E)
E_exp_in    = E_exp[in_range]
sig_exp_in  = sig_exp[in_range]

# Interpola tu curva teórica en las energías experimentales (filtradas)
sig_th_on_exp = np.interp(E_exp_in, E_th, sig_th)

# ====== 1) Factor X por mínimos cuadrados (sin intercepto) ======
num = np.sum(sig_th_on_exp * sig_exp_in)
den = np.sum(sig_th_on_exp * sig_th_on_exp)
X_ls = num / den if den > 0 else np.nan

# ====== 2) Estimación robusta: mediana de (exp/th) ======
mask_ratio = np.abs(sig_th_on_exp) > EPS
ratios = sig_exp_in[mask_ratio] / sig_th_on_exp[mask_ratio]
X_med = np.median(ratios) if ratios.size else np.nan

# ====== Guardar tabla punto a punto ======
# Incluye: E, exp, th_interp, ratio exp/th, residuo con X_ls
ratio_full   = np.full_like(E_exp_in, np.nan, dtype=float)
ratio_full[mask_ratio] = sig_exp_in[mask_ratio] / sig_th_on_exp[mask_ratio]
resid_ls = X_ls * sig_th_on_exp - sig_exp_in

out_table = f"scaling_vs_exp_Ege_{THR_E:.2f}.dat"
header = (
    "E_exp_eV  sigma_exp  sigma_th_interp  ratio_exp_over_th  resid_with_Xls\n"
    f"# Ajuste por LS (sin intercepto) en E >= {THR_E} eV\n"
)
cols = np.column_stack([E_exp_in, sig_exp_in, sig_th_on_exp, ratio_full, resid_ls])
np.savetxt(out_table, cols, header=header, comments="", fmt="%.10g")
print(f"[OK] Tabla guardada: {out_table}")

# ====== Reporte corto ======
print("\n=== Factor de escala (E >= {:.2f} eV) ===".format(THR_E))
print(f"X (LS, sin intercepto)     = {X_ls:.4g}   ->  1/X = {1.0/X_ls:.4g}" if np.isfinite(X_ls) and X_ls!=0 else "X (LS) indefinido")
print(f"X_med (mediana exp/th)     = {X_med:.4g}   ->  1/X_med = {1.0/X_med:.4g}" if np.isfinite(X_med) and X_med!=0 else "X_med indefinido")

# (Opcional) escribe también el resumen al final del archivo
with open(out_table, "a") as f:
    f.write("\n# === Resumen ===\n")
    f.write(f"# X_LS   = {X_ls}\n")
    f.write(f"# 1/X_LS = {1.0/X_ls if np.isfinite(X_ls) and X_ls!=0 else np.nan}\n")
    f.write(f"# X_med  = {X_med}\n")
    f.write(f"# 1/X_med= {1.0/X_med if np.isfinite(X_med) and X_med!=0 else np.nan}\n")
