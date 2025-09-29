import numpy as np

archivos = ['sigma_1TAp.dat', 'sigma_1TApp.dat', 'sigma_2TApp.dat', 'sigma_1SAp.dat']

dat1TAp = np.loadtxt(archivos[0])
dat1TApp = np.loadtxt(archivos[1])
dat2TApp = np.loadtxt(archivos[2])
dat1SAp = np.loadtxt(archivos[3])

aver = np.zeros(len(dat1TApp[:,0]))
energia = dat1TApp[:,0] 
for i in range(len(dat1TApp[:,0])):
    if dat1TAp[i,0] <= 4.0 and dat1TApp[i,0] <= 4.0 and dat2TApp[i,0] <= 4.0:
        # aver[i] = (dat1TAp[i,1] + dat1TApp[i,1] + dat2TApp[i,1]) / 3.0
    #    aver[i] = (dat1TAp[i,1]*0.3 + dat1TApp[i,1]*0.4 + dat2TApp[i,1]*0.3)
       aver[i] = (dat1TAp[i,1]*0.3331061327556313 + dat1TApp[i,1]*0.3331061327556313 + dat2TApp[i,1]*0.33375675259177817)
       #aver[i] = (dat1TAp[i,1]*0.25 + dat1TApp[i,1]*0.5 + dat2TApp[i,1]*0.25)

# Guardar resultado
tripletes = np.column_stack((energia, aver))
# np.savetxt('meanCS.dat', resultado, header='Energía (eV)    Mean CS (A^2)')

nit = 50
nspec = 3
ndat = int(nit/nspec)+1
avertot = np.zeros((len(dat1SAp[:,0]),nit))
energia = dat1SAp[:,0]
maxsigma = np.max(dat1SAp[:,1])
for i in range(len(dat1SAp[:,0])):
    if dat1SAp[i,0] <= 2.5 and tripletes[i,0] <= 2.5 and tripletes[i,0] > 0.0:
        # sing = (dat1SAp[i,1]/maxsigma)*0.1
        # avertot[i] = sing + tripletes[i,1]
        # dat1SAp[i,1] = (2*dat1SAp[i,1])*(2/5)
        # dat1SAp[i,1] = (dat1SAp[i,1])*(2/5)
        for j in range(0,nit,nspec):
            a = 0.001*(j+1)
            b = 1.0 - a
            print(a,b,j)
            avertot[i,j] = dat1SAp[i,1]*a + tripletes[i,1]*b
# Guardar resultado
resultado = np.column_stack((energia, avertot))
np.savetxt('mean_SingNoSOC_Trip.dat', resultado)