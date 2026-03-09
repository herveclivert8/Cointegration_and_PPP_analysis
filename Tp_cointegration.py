# Créé le 01/05/2021 en Python 3.7

import pandas as pd

"""
    PREPARATION DU DF EN RAJOUTTANT LES SERIES DES INDICES
        Données brutes :
            Taux d'inflation - déflateur du PIB.
                On a deux indices d'inflation
                  Premièrement : indice des prix à la consommation Indice de Lapers
                  Dexièmement : Déflateur du PIB
            Taux de change (moyenne annuelle, valeur moyenne):
                Taux de change USD_MGF 1$ vaut la valeur dans cette série;
                Taux de change XOF_MGF 1CFA vaut la valeur dans la série;
                Taux de change USD_XOF 1$ vaut la valeur dans la série.
        Les périodes 0 à 59 : les années de 1960 à 2019
"""

df = pd.read_csv('Cointegration.csv', sep = '\t')
inf_mg=list(df.INFLATION_MG)
inf_ci=list(df.INFLATION_XOF)

def list_indice(x):
    indice=[1 for _ in range(1960,2020)]
    for k in range(59):
        indice[k+1]=indice[k]*(1+x[k+1]/100)
    return pd.Series([100*a for a in indice])


dolar_mga=list(df.USD_MGF)
dolar_mga=[x/5 for x in df.USD_MGF]
USD_MGA=pd.Series(dolar_mga)


"""
    AJOUT DES SERIES DES INDICES
"""
df.insert(4, 'IND_MGA', list_indice(inf_mg) )
df.insert(5, 'IND_CI', list_indice(inf_ci) )



"""
    PREPARATION DES SEIRS EN MGA:
    SERIE USD_MGA (LA SERIE ORIGINALE EST   USD_MGF)
    SERIE XOF_MGA (LA SERIE ORIGINALE EST    XOF_MGF)
"""
dolar_mga=list(df.USD_MGF)
USD_MGA=pd.Series([x/5 for x in df.USD_MGF])

xof_mga=list(df.XOF_MGF)
XOF_MGA=pd.Series([x/5 for x in df.XOF_MGF])





"""
    AJOUT DES SERIES DES TAUX DE CHANGE % MGA
"""
df.insert(2, 'USD_MGA', USD_MGA )
df.insert(3, 'XOF_MGA', XOF_MGA )




"""
    SEIRES p,p*, s et z
"""


from math import log as ln

"""
    SERIES  p_t et p*_t
"""
p=list(df.IND_MGA) # source BM - > déflateur du PIB malagasy
p=pd.Series([ln(x) for x in p])
p_star=list(df.IND_CI) # source BM - > déflateur du PIB Côte d'Ivoir
p_star=pd.Series([ln(x) for x in p_star])


"""
    SERIE z_t
"""
x=list(df.USD_MGA)
y=list(df.USD_XOF)
z=[x[k]/y[k] for k in range(len(x))]
z=pd.Series([ln(a) for a in z]) # Série XOF -> MGA en passant par le dollar



"""
    SERIE s_t
"""
s=list(df.XOF_MGA)
s=pd.Series([ln(a) for a in s])





# QUESTION 1 : ABSENCE D'OPPORTUNITE D'ARBITRAGE

import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api
model = statsmodels.formula.api.ols('z ~ s', data = df)
result = model.fit()
result.summary()

"""
  OLS Regression Results
==============================================================================
Dep. Variable:                      z   R-squared:                       1.000
Model:                            OLS   Adj. R-squared:                  1.000
Method:                 Least Squares   F-statistic:                 3.259e+08
Date:                Mon, 21 Jun 2021   Prob (F-statistic):          1.89e-197
Time:                        08:53:14   Log-Likelihood:                 340.22
No. Observations:                  60   AIC:                            -676.4
Df Residuals:                      58   BIC:                            -672.2
Df Model:                           1
Covariance Type:            nonrobust
==============================================================================
                 coef    std err          t      P>|t|      [0.025      0.975]
------------------------------------------------------------------------------
Intercept     -0.0006      0.000     -4.677      0.000      -0.001      -0.000
s              0.9998   5.54e-05   1.81e+04      0.000       1.000       1.000
==============================================================================
Omnibus:                       68.278   Durbin-Watson:                   1.721
Prob(Omnibus):                  0.000   Jarque-Bera (JB):              602.063
Skew:                          -3.124   Prob(JB):                    1.83e-131
Kurtosis:                      17.205   Cond. No.                         2.97
==============================================================================


"""

# RESPECIFICATION DU MODELE z= a+ b*s +eps en z-s=a+eps

"""
    Création de la série q=z-s
"""
y=list(z)
x=list(s)
q=pd.Series([y[k]-x[k] for k in range(len(y))])
id=pd.Series([1 for k in range(len(y))])

model1 = statsmodels.formula.api.ols('q ~ id -1 ', data = df)
"""
    - 1 siginie qu'on ne rajoute pas la constante dans le modèle
    Pourquoi?  car id le remplace déjà.
"""
result1 = model1.fit()
res1=result1.resid




res=result.resid
# Représentation graphique des residus
fig, courbe = plt.subplots(figsize=(10, 4))
courbe.plot(df.Annee,res1)
courbe.set_xlabel('Annee[t] : de 1960  à 2019')
courbe.set_ylabel('Résudus du modèle d\'AOA')
#plt.show()


# QUESTION 2

"""
    REPRESENTATIONS GRAPHIQUES DES COURBES
"""




import matplotlib.pyplot as plt
import statsmodels.api as sm

# Graphiques du taux de change CFA % MGA
fig, courbe1 = plt.subplots(figsize=(10, 4))
courbe1.plot(df.Annee,s)
courbe1.set_xlabel('Annee[t] : de 1960  à 2019')
courbe1.set_ylabel('Taux de change CFA - MGA')
#plt.show()


"""
# Graphiques du taux de change USD % MGA
fig, courbe2 = plt.subplots(figsize=(10, 4))
courbe2.plot(df.Annee,df.USD_MGA )
courbe2.set_xlabel('Annee[t] : de 1960  à 2019')
courbe2.set_ylabel('Taux de change USD - MGA')
plt.show()
"""


# Graphiques de l'évolution des indices d'inflation du CFA
fig, courbe3 = plt.subplots(figsize=(10, 4))
courbe3.plot(df.Annee,p_star )
courbe3.set_xlabel('Annee[t] : de 1960  à 2019')
courbe3.set_ylabel('Indices d\'Inflation du CFA')
#plt.show()

# Graphiques de l'évolution des indices d'inflation du MGA
fig, courbe4 = plt.subplots(figsize=(10, 4))
courbe4.plot(df.Annee,p )
courbe4.set_xlabel('Annee[t] : de 1960  à 2019')
courbe4.set_ylabel('Indices d\'Inflation du MGA')
#plt.show()




# Graphiques du ratio r_t avec r_t=p_t-p_star_t
"""
    Comme   p_t=log(Indice d'inflation MGA)
            p_star_t= log(Indice d'inflation MGA)
    Alors:
            r_t=p_t-p_star_t
            r_t=log(Indice d'inflation MGA /Indice d'inflation XOF)

    C'est-à-dire que :
            Le ratio r_t donne le logarithme du coefficient multiplicateur
            Indice d'inflation MGA /Indice d'inflation XOF

"""
r=pd.Series([p_star[k]- p[k] for k in range(len(p))])



fig, courbe5 = plt.subplots(figsize=(10, 4))
courbe5.plot(df.Annee,r )
courbe5.set_xlabel('Annee[t] : de 1960  à 2019')
courbe5.set_ylabel('Log du rapport des  indices d\'inflation XOR-MGA')
plt.show()


# Graphiques du ratio taux de change réel XOF - MGA
"""
Le taux de change XOF -MGA permet de connaire la
quanité de monnaie MGA contre 1XOF (dans le domaine monétaire).
Par exemple, 1 XOF = x MGA.
Dans ce exemple, 1XOF correspond à une quanté de bien réel.
Si cette quanté a été échangé avec y quantité de bien réel (MGA) à la période 0
et s'échage contre y' quantité de même bien (MGA) alors taux de change réel y'/y
 Afin d'obtenir l'équivalent de y'/y dans le domaine monétaire,
 on calcule le taux de change réel par le
 rapport taux change / (rapport des indices d'inflation)

On notera q la série s-r
"""
q=pd.Series([s[k]-r[k] for k in range(len(s))])

fig, courbe6 = plt.subplots(figsize=(10, 4))
courbe6.plot(df.Annee,q )
courbe6.set_xlabel('Annee[t] : de 1960  à 2019')
courbe6.set_ylabel('Taux de change réel XOF/MGA')
plt.show()



# QUESTION 3 - TESTS RU
from statsmodels.tsa.stattools import adfuller
def adf_test(timeseries, model):
    """
        Paramètres:
            timeseries : la série à tester pour la présence de RU
            modèle : prend la valeur 1,2 ou 3

        Retour :
            affichage des statistiques pour valider ou non l'hypothèse nulle
            présence de RU

        Traitrements :
            adfuller : c'est une fonction prédéf de statsmodels
            qui pour arguments série, regression : choix du modèle
            autolag détermine le delai de maximum dans le modèle.
            On peut choisir AIC, BIC,...

    """
    assert 1<= model and model<=3
    reg=""
    if model==3:
        reg='ct'
    elif model==2:
        reg= 'c'
    else:
        reg='nc'
    print ('Résultats de ADF  : modèle', model)
    adftest = adfuller(timeseries, regression=reg, autolag='AIC')
    print('ADF Statistic: %f' % adftest[0])
    print('p-value: %f' % adftest[1])
    print('Retard utilisé:%f' % adftest[2])
    print("Nombre d'observations : %f" % adftest[3])
    print("Critère d'info AIC : %f" % adftest[5])
    print('Critical Values:')
    for key,value in adftest[4].items():
        print('\t%s: %.3f' % (key, value))
    return adftest
# TEST ADF AVEC LE MODELE 3
"""
>>> adf_test(s,3)
Résultats de ADF  : modèle 3
ADF Statistic: -2.147918     %%%%%%%%%% Tendance non significative
p-value: 0.519181
Retard utilisé:1.000000
Nombre d'observations : 58.000000
Critère d'info AIC : -17.172921
Critical Values:
	1%: -4.124               %%%%%%%%%%%%%% Présence de RU, quel que soit le seuil
	5%: -3.489
	10%: -3.173
(-2.14791811884742,
 0.519181263516059,
 1,
 58,
 {'1%': -4.123996164459387,
  '10%': -3.172910779449752,
  '5%': -3.4891051933248596},
 -17.172920533210473)

RESULTATS :
    La tendance n'est pas significative (on peut prendre p-value =0,5)
    La série a une RU - > Série DS

"""

# TEST ADF AVEC LE MODELE 2

"""
Résultats de ADF  : modèle 2
ADF Statistic: 0.256896         %%%%%%%%%%%%% Constante non signif
p-value: 0.975278
Retard utilisé:1.000000
Nombre d'observations : 58.000000
Critère d'info AIC : -14.051655
Critical Values:               %%%%%%%%%%%%%% RU
	1%: -3.548
	5%: -2.913
	10%: -2.594
(0.2568964856462671,
 0.975278162134267,
 1,
 58,
 {'1%': -3.548493559596539,
  '10%': -2.594129155766944,
  '5%': -2.912836594776334},
 -14.051655250349441)

RESULTAT :
    Constante non significative
    Présence de Racine unité
"""

diff_s=pd.Series([s[k]-s[k-1] for k in range(1,len(s))])
annee=pd.Series([df.Annee[k] for k in range(1,len(s))])
fig, courbe7 = plt.subplots(figsize=(10, 4))
courbe7.plot(annee,diff_s )
courbe7.set_xlabel('Annee[t] : de 1961  à 2019')
courbe7.set_ylabel('Série de différence du taux de change XOF-MGA')
plt.show()

"""
Conclusion.
La série (s_t) est I(1)
La série (r_t) est I(1)

Par contre la série (s_t-r_t) n'est pas I(0).

Donc, les séries (s_t) et (r_t) ne sont pas cointegrées.


"""


# QUESTION 5
"""
Indice de pouvoirs d'achat

Conclursion : pas de parité du pouvoir d'achat
(perte de pouvoir d'achat réel de MGA par rapport XOF)


"""
