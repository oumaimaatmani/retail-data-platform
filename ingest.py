import pandas as pd
from sqlalchemy import create_engine
BASE = 'postgresql+psycopg2://admin:admin123@localhost:5432/'
KEYS = dict(commandes='commande_id',lignes_commandes='ligne_id',clients='client_id',produits='produit_id',magasins='magasin_id')
def acquire():
    oltp = create_engine(BASE+'retail_oltp')
    return dict(commandes=pd.read_sql('SELECT * FROM commandes',oltp),lignes_commandes=pd.read_sql('SELECT * FROM lignes_commandes',oltp),clients=pd.read_json('data/clients.json'),produits=pd.read_csv('data/produits.csv'),magasins=pd.read_csv('data/magasins.csv'))
def validate(s):
    for n,df in s.items():
        print(n,len(df),df.dtypes.to_dict(),df.isna().sum().to_dict(), 'doublons:',df.duplicated().sum())
        if df.isna().any().any() or not df[KEYS[n]].is_unique: raise ValueError(f'Qualité invalide : {n}')
    l,c=s['lignes_commandes'],s['commandes']
    for a,b,k in [(l,c,'commande_id'),(l,s['produits'],'produit_id'),(c,s['clients'],'client_id'),(c,s['magasins'],'magasin_id')]:
        if not a[k].isin(b[k]).all(): raise ValueError(f'Référence invalide : {k}')
    if not (l.quantite>0).all() or not (l[['prix_unitaire','cout_unitaire']]>=0).all().all(): raise ValueError('Mesures invalides')
if __name__=='__main__':
    s=acquire(); validate(s)
    test=s.copy(); test['clients']=pd.concat([s['clients'],s['clients'].iloc[:1]],ignore_index=True)
    try: validate(test)
    except ValueError as e: print('Test doublon rejeté :',e)
    else: raise RuntimeError('Le test doublon aurait dû échouer')
    with create_engine(BASE+'retail_dw').begin() as conn:
        for n,df in s.items(): df.to_sql(n,conn,schema='staging',if_exists='replace',index=False,chunksize=5000)
    print('Ingestion terminée')
