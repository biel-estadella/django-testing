# django-testing

## Testing a Django

#### Instal·lació

Primer, creeu un entorn virtual python. Després:

1. Cloneu el repo
2. Instal·leu els requeriments amb `pip install -r requirements.txt`.
3. Executeu les migracions: `python3 manage.py migrate`.
4. Comproveu que podeu accedir a `/polls` o a `/admin`.
5. Creeu un super usuari (admin): `python3 manage.py createsuperuser`.
6. Comproveu que podeu accedir a `/admin`.
7. Des del panell de control, entreu unes poques preguntes (question) a la base de dades i algunes opcions (choice) per a cada pregunta.

#### Testing

Per executar els tests: `python3 manage.py test polls`.

### ATENCIÓ: Després de fer PULL

Recordeu que potser és necessari instal·lar nous requeriments i executar migracions (punts 2 i 3).

