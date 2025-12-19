# Usa una imagen base oficial de Python
FROM python:3.13

# Copia los archivos de la aplicación al contenedor
COPY ./app/. /app
COPY ./requirements.txt /app

# Establece el directorio de trabajo en el contenedor
WORKDIR /app

# Instala las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Expone el puerto que usará Flask
EXPOSE 5006

ENV FLASK_APP=app.py
ENV TYPE_ENV=MOCK
ENV API_URL_FLIGHTS=https://gitlab.com/flight-events

# Define el comando de inicio
CMD ["flask", "run", "--host=0.0.0.0","--port=5006"]
