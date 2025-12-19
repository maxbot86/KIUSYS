#DEFINICION DE CONSTANTES UTILIZADAS EN LA APP
# Hay que definir si sin variables a cambiar en tiempo de ejecucion
# o quedan como constantes, 
from dotenv import load_dotenv
import os

#===ENV VARS = ===================
load_dotenv()

MAXIMO_HS_NEXO = 4
MAXIMO_HS_VIAJE = 24


TYPE_ENV = os.getenv("TYPE_ENV")
API_URL_FLIGHTS = os.getenv("API_URL_FLIGHTS")